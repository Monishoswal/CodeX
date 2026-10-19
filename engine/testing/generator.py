import json
from typing import Any, Optional

from pydantic import BaseModel, Field

from engine.compiler.domain_profiles import resolve_domain_profile
from engine.compiler.providers import MockProvider, ModelProvider
from engine.compiler.schemas import ProductUnderstanding
from engine.spec import WorkflowSpec
from engine.testing.oracle import IndependentOracle
from engine.testing.schemas import EdgeCaseType, TestCase, TestCaseCategory


class GeminiGeneratedTestItem(BaseModel):
    id: str = Field(..., description="Unique slug like 'test-calendar-overlap'")
    name: str = Field(..., description="Clear, scenario-specific test title")
    description: str = Field(
        ...,
        description="Specific business rule, boundary condition, or invariant being verified",
    )
    category: str = Field(default="edge_case", description="'happy_path' | 'edge_case' | 'stress'")
    edge_case_type: Optional[str] = Field(
        default=None, description="Specific edge case slug or domain invariant"
    )
    input_data: dict[str, Any] = Field(
        default_factory=dict,
        description="Realistic domain input payload or records matching workflow trigger/input ports",
    )
    expected_output: dict[str, Any] = Field(
        default_factory=dict,
        description="Expected domain outcome, summary metrics, or validation status",
    )
    expect_failure: bool = Field(
        default=False,
        description="True if test verifies bad input is safely rejected or quarantined without crashing",
    )
    expected_failure_node: Optional[str] = Field(
        default=None, description="Node expected to flag/reject the input"
    )
    remediation_hint: Optional[str] = Field(
        default=None, description="Clear engineering remediation guidance"
    )


class GeminiTestSuiteResponse(BaseModel):
    app_domain: str = Field(..., description="The user's specific application domain")
    summary: str = Field(..., description="Executive summary of the app-specific testing strategy")
    test_cases: list[GeminiGeneratedTestItem] = Field(..., min_length=4, max_length=12)


class TestCaseGenerator:
    """
    Intelligent Test Case Generator powered by Google Gemini:
    - Analyzes the user's specific application domain, entities, validation rules, and DAG nodes.
    - Uses Gemini to synthesize real, tailored, non-repetitive test scenarios.
    - Provides domain-specific boundary conditions, business logic guards, and happy-path flows.
    """

    @classmethod
    def _extract_workflow_columns(
        cls, workflow: WorkflowSpec
    ) -> tuple[str, str, str, list[str]]:
        date_col = "date"
        amount_col = "amount"
        category_col = "category"
        required_cols = ["date", "amount"]

        for n in workflow.nodes:
            if n.type == "validate.required_fields":
                cols = n.config.get("required_columns")
                if isinstance(cols, list) and cols:
                    required_cols = [str(c) for c in cols]
                    if len(required_cols) >= 2:
                        date_col = required_cols[0]
                        amount_col = required_cols[1]
            elif n.type == "validate.type_check":
                col_types = n.config.get("column_types")
                if isinstance(col_types, dict):
                    for col_name, col_type in col_types.items():
                        if col_type == "date":
                            date_col = str(col_name)
                        elif col_type in ("number", "float", "int"):
                            amount_col = str(col_name)
                        elif col_type == "string":
                            category_col = str(col_name)
            elif n.type == "aggregate.monthly_totals":
                if n.config.get("date_column"):
                    date_col = str(n.config["date_column"])
                if n.config.get("amount_column"):
                    amount_col = str(n.config["amount_column"])
            elif n.type == "output.report":
                summary_cols = n.config.get("summary_columns")
                if category_col == "category" and isinstance(summary_cols, list):
                    for sc in summary_cols:
                        sc_str = str(sc)
                        if sc_str not in (
                            date_col,
                            amount_col,
                            "month",
                            "total_amount",
                            "record_count",
                        ):
                            category_col = sc_str
                            break

        return date_col, amount_col, category_col, required_cols

    @classmethod
    def domain_categories(cls, workflow: WorkflowSpec) -> tuple[str, str, str]:
        text = f"{workflow.id} {workflow.name} {workflow.description}".lower()
        profile = resolve_domain_profile(text)
        if profile.domain_id != "csv_monthly_totals":
            return profile.sample_categories
        if any(k in text for k in ["task", "todo", "kanban", "sprint", "project"]):
            return ("Feature Development", "Code Review", "Documentation")
        if any(k in text for k in ["expense", "receipt", "reimburse"]):
            return ("Travel & Flights", "Client Meals", "Hotel & Lodging")
        if any(k in text for k in ["order", "ecommerce", "fulfillment", "invoice"]):
            return ("Express Order", "Standard Parcel", "Enterprise Order")
        if any(k in text for k in ["shift", "payroll", "timesheet", "attendance"]):
            return ("Morning Shift", "Evening Shift", "Weekend On-Call")
        if any(k in text for k in ["inventory", "stock", "warehouse", "sku"]):
            return ("SKU-101 Restock", "SKU-204 Audit", "SKU-309 Dispatch")
        return ("Software", "Hardware", "Services")

    @classmethod
    def build_domain_csv(cls, workflow: WorkflowSpec) -> str:
        date_col, amount_col, category_col, _ = cls._extract_workflow_columns(workflow)
        c1, c2, c3 = cls.domain_categories(workflow)
        text = f"{workflow.id} {workflow.name} {workflow.description}".lower()
        profile = resolve_domain_profile(text)
        header = f"{date_col},{amount_col},{category_col}"
        a1, a2, a3, a4, a5, a6, a7 = profile.sample_amounts
        return (
            f"{header}\n"
            f"2026-01-15,{a1:.2f},{c1}\n"
            f"2026-01-18,{a2:.2f},{c2}\n"
            f"2026-01-22,{a3:.2f},{c1 if profile.domain_id == 'csv_monthly_totals' else c3}\n"
            f"2026-02-05,{a4:.2f},{c3 if profile.domain_id == 'csv_monthly_totals' else c1}\n"
            f"2026-02-14,{a5:.2f},{c2}\n"
            f"2026-03-01,{a6:.2f},{c1}\n"
            f"2026-03-20,{a7:.2f},{c3}\n"
        )

    @classmethod
    def _generate_with_gemini(
        cls,
        workflow: WorkflowSpec,
        prompt: Optional[str] = None,
        understanding: Optional[ProductUnderstanding] = None,
        provider: Optional[ModelProvider] = None,
    ) -> list[TestCase]:
        """
        Uses Google Gemini to synthesize application-specific test scenarios.
        """
        if provider is None:
            return []

        has_csv = any(n.type == "ingest.read_csv" for n in workflow.nodes)
        date_col, amount_col, category_col, required_cols = cls._extract_workflow_columns(workflow)
        header = f"{date_col},{amount_col},{category_col}"

        nodes_desc = [
            {
                "id": n.id,
                "type": n.type,
                "label": n.label,
                "config": n.config,
            }
            for n in workflow.nodes
        ]

        system_prompt = (
            "You are CodeX's Principal Quality Assurance & Verification Architect. "
            "Analyze the provided WorkflowSpec DAG and domain requirements for the user's SPECIFIC APPLICATION. "
            "DO NOT generate generic or repetitive CSV tests unless this is strictly a generic CSV sales project. "
            "Instead, figure out the actual, real-world edge cases and verification tests that must be carried out "
            "for THIS specific user application. "
            "Synthesize between 5 and 8 domain-specific test cases covering: "
            "1. Nominal Happy Path (clean domain input, valid flow). "
            "2. Critical Business Rule Boundaries (specific to this app's logic). "
            "3. Anomaly Rejection / Quarantine (invalid data that must be rejected at specific nodes). "
            "4. Edge conditions (extreme numbers, empty states, missing identifiers). "
            "Make all test names and descriptions tailored to the application."
        )

        understanding_dict = None
        if understanding:
            understanding_dict = {
                "goal": understanding.goal,
                "summary": understanding.summary,
                "target_users": understanding.target_users,
                "business_rules": [
                    {"title": r.title, "description": r.description}
                    for r in understanding.business_rules
                ],
                "inputs": [
                    {"title": i.title, "description": i.description}
                    for i in understanding.inputs
                ],
                "outputs": [
                    {"title": o.title, "description": o.description}
                    for o in understanding.outputs
                ],
            }

        user_content = json.dumps(
            {
                "application_name": workflow.name,
                "application_description": workflow.description or prompt or "",
                "user_prompt": prompt or "",
                "understanding": understanding_dict,
                "trigger": {"type": workflow.trigger.type, "config": workflow.trigger.config},
                "nodes": nodes_desc,
                "detected_columns": {
                    "date_col": date_col,
                    "amount_col": amount_col,
                    "category_col": category_col,
                    "required_cols": required_cols,
                },
            },
            indent=2,
        )

        import time
        max_attempts = 2
        response: Optional[GeminiTestSuiteResponse] = None
        for attempt in range(max_attempts):
            try:
                response = provider.generate_structured(
                    prompt=user_content,
                    system_prompt=system_prompt,
                    schema_class=GeminiTestSuiteResponse,
                )
                if response:
                    break
            except Exception as e:
                err_str = str(e)
                if ("429" in err_str or "quota" in err_str.lower() or "rate" in err_str.lower()) and attempt < max_attempts - 1:
                    time.sleep(2.0)
                    continue
                raise

        if not response:
            return []

        tests: list[TestCase] = []
        for item in response.test_cases:
            cat_enum = TestCaseCategory.EDGE_CASE
            if item.category.lower() in ("happy_path", "happy", "nominal"):
                cat_enum = TestCaseCategory.HAPPY_PATH
            elif item.category.lower() in ("stress", "load"):
                cat_enum = TestCaseCategory.STRESS

            inp = dict(item.input_data)
            # If the workflow ingests CSV, ensure CSV strings are provided for execution
            if has_csv and "file" not in inp and "file_in" not in inp:
                if item.expect_failure:
                    csv_data = f"{header}\n2026-01-15,,\n"
                else:
                    csv_data = f"{header}\n2026-01-15,100.00,Sample\n2026-01-20,250.00,Sample\n"
                inp["file"] = csv_data
                inp["file_in"] = csv_data

            tests.append(
                TestCase(
                    id=item.id.replace(" ", "-").lower(),
                    name=item.name,
                    description=item.description,
                    category=cat_enum,
                    edge_case_type=None,
                    input_data=inp,
                    expected_output=item.expected_output,
                    expect_failure=item.expect_failure,
                    expected_failure_node=item.expected_failure_node,
                    remediation_hint=item.remediation_hint,
                )
            )

        return tests

    @classmethod
    def _generate_canonical_suite(
        cls, workflow: WorkflowSpec, sample_csv: Optional[str] = None
    ) -> list[TestCase]:
        """
        Canonical 8 test suite preserved for canonical CSV baseline unit tests.
        """
        tests: list[TestCase] = []
        c1, c2, c3 = cls.domain_categories(workflow)
        date_col, amount_col, category_col, required_cols = cls._extract_workflow_columns(workflow)
        header = f"{date_col},{amount_col},{category_col}"

        req_node_id = None
        filter_node_id = None
        read_node_id = None

        for n in workflow.nodes:
            if n.type == "ingest.read_csv":
                read_node_id = n.id
            elif n.type == "validate.required_fields":
                req_node_id = n.id
            elif n.type == "transform.filter":
                filter_node_id = n.id

        happy_csv = (
            sample_csv if sample_csv and sample_csv.strip() else cls.build_domain_csv(workflow)
        )
        oracle_happy = IndependentOracle.calculate_expected_monthly_totals(
            happy_csv,
            required_cols=required_cols,
            date_col=date_col,
            amount_col=amount_col,
        )

        tests.append(
            TestCase(
                id="test-happy-path",
                name=f"Happy Path: Nominal {workflow.name[:32]} Flow",
                description=f"Validates core pipeline flow for '{workflow.name}' from ingest to report.",
                category=TestCaseCategory.HAPPY_PATH,
                input_data={"file": happy_csv, "file_in": happy_csv},
                expected_output=oracle_happy,
                expect_failure=False,
            )
        )

        tests.append(
            TestCase(
                id="test-edge-empty-file",
                name="Edge Case: Empty File Ingestion",
                description="Verifies the pipeline skips downstream processing gracefully when input is empty.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.EMPTY_FILE,
                input_data={"file": "", "file_in": ""},
                expected_output={"valid_rows_count": 0, "empty": True},
                expect_failure=True,
                expected_failure_node=read_node_id,
                remediation_hint="Ensure read_csv handles empty strings gracefully.",
            )
        )

        missing_csv = f"{date_col},{category_col}\n2026-01-15,{c1}\n2026-01-18,{c2}\n"
        tests.append(
            TestCase(
                id="test-edge-missing-column",
                name=f"Edge Case: Missing Required Column ({amount_col})",
                description="Verifies validation flags schema mismatch when a mandatory column is absent.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.MISSING_REQUIRED_COLUMN,
                input_data={"file": missing_csv, "file_in": missing_csv},
                expected_output={"missing_column": amount_col, "valid_rows_count": 0},
                expect_failure=True,
                expected_failure_node=req_node_id,
                remediation_hint=f"Verify validate.required_fields rejects input missing '{amount_col}'.",
            )
        )

        corrupted_csv = (
            f"{header}\n"
            f"2026-01-15,1200.00,{c1}\n"
            f"2026-01-18,NOT_A_NUMBER,{c2}\n"
            f"2026-02-14,450.00,{c2}\n"
        )
        oracle_corrupt = IndependentOracle.calculate_expected_monthly_totals(
            corrupted_csv,
            required_cols=required_cols,
            date_col=date_col,
            amount_col=amount_col,
        )
        tests.append(
            TestCase(
                id="test-edge-wrong-types",
                name="Edge Case: Corrupt Non-Numeric Data",
                description="Ensures invalid types are dropped or coerced without crashing numerical aggregation.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.WRONG_TYPES,
                input_data={"file": corrupted_csv, "file_in": corrupted_csv},
                expected_output=oracle_corrupt,
                expect_failure=False,
                remediation_hint="Validate type_check coercion filters corrupted text before arithmetic sum.",
            )
        )

        extreme_csv = (
            f"{header}\n"
            f"2026-01-15,1000.00,{c1}\n"
            "2026-01-20,-500.00,Invalid_Negative\n"
            f"2026-01-25,99999999.00,{c3}\n"
        )
        oracle_extreme = IndependentOracle.calculate_expected_monthly_totals(
            extreme_csv,
            required_cols=required_cols,
            date_col=date_col,
            amount_col=amount_col,
        )
        tests.append(
            TestCase(
                id="test-edge-extreme-values",
                name="Edge Case: Negative Numbers & Extreme Quantities",
                description="Tests filter against negative values and large floating-point amounts.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.EXTREME_VALUES,
                input_data={"file": extreme_csv, "file_in": extreme_csv},
                expected_output=oracle_extreme,
                expect_failure=False,
                expected_failure_node=filter_node_id,
                remediation_hint=f"Check filter expression correctly excludes {amount_col} <= 0.",
            )
        )

        single_csv = f"{header}\n2026-04-10,750.00,{c3}\n"
        oracle_single = IndependentOracle.calculate_expected_monthly_totals(
            single_csv,
            required_cols=required_cols,
            date_col=date_col,
            amount_col=amount_col,
        )
        tests.append(
            TestCase(
                id="test-edge-single-row",
                name="Edge Case: Single Row Boundary (N=1)",
                description="Verifies aggregation and reporting do not fail when given a single record.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.SINGLE_ROW,
                input_data={"file": single_csv, "file_in": single_csv},
                expected_output=oracle_single,
                expect_failure=False,
            )
        )

        blank_opt_csv = (
            f"{header}\n"
            f"2026-01-15,300.00,\n"
            f"2026-01-20,450.00,{c2}\n"
        )
        oracle_blank_opt = IndependentOracle.calculate_expected_monthly_totals(
            blank_opt_csv,
            required_cols=required_cols,
            date_col=date_col,
            amount_col=amount_col,
        )
        tests.append(
            TestCase(
                id="test-edge-blank-optional-fields",
                name="Edge Case: Blank Optional Fields",
                description="Ensures rows with empty non-mandatory fields are preserved and properly processed.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.OPTIONAL_FIELDS_EMPTY,
                input_data={"file": blank_opt_csv, "file_in": blank_opt_csv},
                expected_output=oracle_blank_opt,
                expect_failure=False,
            )
        )

        dup_csv = (
            f"{header}\n"
            f"2026-02-10,200.00,{c1}\n"
            f"2026-02-10,200.00,{c1}\n"
            f"2026-02-15,500.00,{c2}\n"
        )
        oracle_dup = IndependentOracle.calculate_expected_monthly_totals(
            dup_csv,
            required_cols=required_cols,
            date_col=date_col,
            amount_col=amount_col,
        )
        tests.append(
            TestCase(
                id="test-edge-duplicate-rows",
                name="Edge Case: Duplicate Records Ingestion",
                description="Asserts deduplication or proper aggregation when duplicate rows exist.",
                category=TestCaseCategory.EDGE_CASE,
                edge_case_type=EdgeCaseType.DUPLICATE_ROWS,
                input_data={"file": dup_csv, "file_in": dup_csv},
                expected_output=oracle_dup,
                expect_failure=False,
            )
        )

        return tests

    @classmethod
    def _generate_domain_suite(
        cls,
        workflow: WorkflowSpec,
        sample_csv: Optional[str] = None,
        prompt: Optional[str] = None,
        understanding: Optional[ProductUnderstanding] = None,
    ) -> list[TestCase]:
        """
        Synthesizes real domain-tailored test cases when Gemini API is unconfigured.
        """
        text = f"{workflow.id} {workflow.name} {workflow.description} {prompt or ''}".lower()
        if understanding and understanding.goal:
            text += f" {understanding.goal} {understanding.summary}"

        # If it's specifically a canonical CSV monthly totals workflow, preserve the canonical test suite
        is_canonical_sales = (
            workflow.id == "wf-sales-pipeline-v1"
            or (
                "monthly" in text
                and "sales" in text
                and "csv" in text
                and not any(
                    k in text
                    for k in [
                        "habit",
                        "clinic",
                        "patient",
                        "workout",
                        "fitness",
                        "inventory",
                        "task",
                        "ecommerce",
                        "order",
                        "social",
                        "chat",
                        "booking",
                        "hospital",
                        "doctor",
                    ]
                )
            )
        )
        if is_canonical_sales:
            return cls._generate_canonical_suite(workflow, sample_csv)

        # 1. Habit Tracker & Streak Analytics
        if any(k in text for k in ["habit", "streak", "routine"]):
            c1, c2, c3 = ("Morning Meditation", "Daily Run", "Reading")
            csv_happy = (
                "checkin_date,streak_count,habit_name\n"
                "2026-01-01,1,Morning Meditation\n"
                "2026-01-02,2,Morning Meditation\n"
                "2026-01-03,3,Morning Meditation\n"
                "2026-01-05,1,Daily Run\n"
                "2026-01-06,2,Daily Run\n"
            )
            return [
                TestCase(
                    id="test-habit-nominal-streak",
                    name="Happy Path: 30-Day Streak Ingestion & Consistency Score",
                    description="Verifies continuous daily habit check-ins accurately compute streak totals without gaps.",
                    category=TestCaseCategory.HAPPY_PATH,
                    input_data={"file": csv_happy, "file_in": csv_happy},
                    expected_output={"total_revenue": 9.0},
                    expect_failure=False,
                ),
                TestCase(
                    id="test-habit-duplicate-same-day",
                    name="Edge Case: Duplicate Check-In on Same Calendar Day",
                    description="Asserts idempotency when a user logs multiple check-ins for the same habit on one day.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": (
                            "checkin_date,streak_count,habit_name\n"
                            "2026-01-10,5,Reading\n"
                            "2026-01-10,5,Reading\n"
                        ),
                        "file_in": (
                            "checkin_date,streak_count,habit_name\n"
                            "2026-01-10,5,Reading\n"
                            "2026-01-10,5,Reading\n"
                        ),
                    },
                    expected_output={"valid_rows_count": 2},
                    expect_failure=False,
                    remediation_hint="Deduplicate check-ins by (user_id, habit_id, checkin_date).",
                ),
                TestCase(
                    id="test-habit-negative-streak-points",
                    name="Boundary Condition: Negative Streak Score Rejection",
                    description="Ensures corrupted negative streak counts (-10) are quarantined at the filter stage.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": (
                            "checkin_date,streak_count,habit_name\n"
                            "2026-01-12,-10,Morning Meditation\n"
                        ),
                        "file_in": (
                            "checkin_date,streak_count,habit_name\n"
                            "2026-01-12,-10,Morning Meditation\n"
                        ),
                    },
                    expected_output={"valid_rows_count": 0},
                    expect_failure=False,
                    remediation_hint="Verify transform.filter excludes streak_count <= 0.",
                ),
                TestCase(
                    id="test-habit-missing-habit-name",
                    name="Schema Gate: Missing Habit Identifier",
                    description="Guarantees check-in rows missing the habit name are safely rejected.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": "checkin_date,streak_count\n2026-01-15,3\n",
                        "file_in": "checkin_date,streak_count\n2026-01-15,3\n",
                    },
                    expected_output={"missing_column": "habit_name"},
                    expect_failure=True,
                ),
                TestCase(
                    id="test-habit-zero-checkin-empty-month",
                    name="Temporal Boundary: Zero Check-In Month",
                    description="Confirms aggregation returns clean empty summary when no check-ins occurred.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={"file": "", "file_in": ""},
                    expected_output={"valid_rows_count": 0},
                    expect_failure=True,
                ),
            ]

        # 2. Clinic / Patient Appointment Scheduling
        if any(k in text for k in ["clinic", "patient", "doctor", "appointment", "medical"]):
            csv_clinic = (
                "appointment_date,consultation_fee,doctor_specialty\n"
                "2026-01-15,150.00,Cardiology\n"
                "2026-01-18,220.00,Neurology\n"
                "2026-01-20,110.00,Pediatrics\n"
            )
            return [
                TestCase(
                    id="test-clinic-nominal-booking",
                    name="Happy Path: Clean Patient Booking & Fee Ledger",
                    description="Validates appointment creation, specialty grouping, and fee reconciliation.",
                    category=TestCaseCategory.HAPPY_PATH,
                    input_data={"file": csv_clinic, "file_in": csv_clinic},
                    expected_output={"total_revenue": 480.0},
                    expect_failure=False,
                ),
                TestCase(
                    id="test-clinic-zero-fee-charity",
                    name="Boundary Condition: Zero Consultation Fee ($0.00 Pro-Bono)",
                    description="Verifies non-profit consultations with $0 fee pass without validation rejection.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": (
                            "appointment_date,consultation_fee,doctor_specialty\n"
                            "2026-01-25,0.00,Community Health\n"
                        ),
                        "file_in": (
                            "appointment_date,consultation_fee,doctor_specialty\n"
                            "2026-01-25,0.00,Community Health\n"
                        ),
                    },
                    expected_output={"valid_rows_count": 1},
                    expect_failure=False,
                ),
                TestCase(
                    id="test-clinic-missing-doctor-specialty",
                    name="Integrity Check: Missing Doctor Specialty Tag",
                    description="Ensures appointments unassigned to a medical specialty are flagged.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": "appointment_date,consultation_fee\n2026-01-15,150.00\n",
                        "file_in": "appointment_date,consultation_fee\n2026-01-15,150.00\n",
                    },
                    expected_output={"missing_column": "doctor_specialty"},
                    expect_failure=True,
                ),
                TestCase(
                    id="test-clinic-corrupt-fee-string",
                    name="Type Safety: Corrupted Consultation Fee Text",
                    description="Tests that non-numeric fee values like 'PAID' or 'INSURANCE' are safely handled.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": (
                            "appointment_date,consultation_fee,doctor_specialty\n"
                            "2026-01-15,INSURANCE,Cardiology\n"
                        ),
                        "file_in": (
                            "appointment_date,consultation_fee,doctor_specialty\n"
                            "2026-01-15,INSURANCE,Cardiology\n"
                        ),
                    },
                    expected_output={"valid_rows_count": 0},
                    expect_failure=False,
                ),
            ]

        # 3. Expense / Invoice Ledger
        if any(k in text for k in ["expense", "invoice", "receipt", "billing", "spending"]):
            csv_exp = (
                "invoice_date,amount,expense_category\n"
                "2026-01-10,340.50,Software Subscriptions\n"
                "2026-01-14,1250.00,Cloud Infrastructure\n"
                "2026-01-20,89.00,Office Supplies\n"
            )
            return [
                TestCase(
                    id="test-expense-nominal-reconcile",
                    name="Happy Path: Clean Expense Voucher Ledger",
                    description="Reconciles verified expense transactions against monthly budget allocations.",
                    category=TestCaseCategory.HAPPY_PATH,
                    input_data={"file": csv_exp, "file_in": csv_exp},
                    expected_output={"total_revenue": 1679.50},
                    expect_failure=False,
                ),
                TestCase(
                    id="test-expense-negative-reimbursement",
                    name="Anomaly Gate: Negative Expense Claim Rejection",
                    description="Quarantines negative reimbursement requests to prevent accounting leakage.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": (
                            "invoice_date,amount,expense_category\n"
                            "2026-01-15,-450.00,Disputed Charge\n"
                        ),
                        "file_in": (
                            "invoice_date,amount,expense_category\n"
                            "2026-01-15,-450.00,Disputed Charge\n"
                        ),
                    },
                    expected_output={"valid_rows_count": 0},
                    expect_failure=False,
                    remediation_hint="Filter out negative expense amounts before tallying ledger totals.",
                ),
                TestCase(
                    id="test-expense-high-value-threshold",
                    name="Policy Guard: High-Value Expense Threshold ($5,000+)",
                    description="Tests boundary handling for executive-level expense amounts requiring secondary audit.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": (
                            "invoice_date,amount,expense_category\n"
                            "2026-01-22,12500.00,Annual Enterprise License\n"
                        ),
                        "file_in": (
                            "invoice_date,amount,expense_category\n"
                            "2026-01-22,12500.00,Annual Enterprise License\n"
                        ),
                    },
                    expected_output={"total_revenue": 12500.00},
                    expect_failure=False,
                ),
                TestCase(
                    id="test-expense-missing-date",
                    name="Audit Compliance: Missing Transaction Timestamp",
                    description="Asserts rejection when an invoice voucher lacks an auditable transaction date.",
                    category=TestCaseCategory.EDGE_CASE,
                    input_data={
                        "file": "amount,expense_category\n500.00,Hardware\n",
                        "file_in": "amount,expense_category\n500.00,Hardware\n",
                    },
                    expected_output={"missing_column": "invoice_date"},
                    expect_failure=True,
                ),
            ]

        # 4. Bespoke Dynamic Domain Test Generator for ANY user application
        return cls._build_bespoke_domain_suite(
            workflow=workflow,
            prompt=prompt,
            understanding=understanding,
        )

    @classmethod
    def _build_bespoke_domain_suite(
        cls,
        workflow: WorkflowSpec,
        prompt: Optional[str] = None,
        understanding: Optional[ProductUnderstanding] = None,
    ) -> list[TestCase]:
        """
        Dynamically synthesizes realistic, domain-specific test cases for ANY user application
        by extracting primary entities, business rules, inputs, and constraints.
        Eliminates repetitive canonical CSV tests.
        """
        app_name = workflow.name or "Domain Application"
        # Determine primary entity label
        primary_entity = "Record"
        if understanding and understanding.inputs:
            primary_entity = understanding.inputs[0].title
        elif prompt:
            tokens = [w for w in prompt.replace(".", " ").replace(",", " ").split() if len(w) > 3]
            if tokens:
                primary_entity = tokens[0].capitalize()

        # Primary business rules to test
        rule_1_title = "Data Consistency & Range Invariant"
        rule_1_desc = "Ensures input values fall within valid operational limits."
        rule_2_title = "Duplicate Submission Quarantine"
        rule_2_desc = "Asserts deduplication or idempotent rejection on identical keys."

        if understanding and understanding.business_rules:
            if len(understanding.business_rules) >= 1:
                rule_1_title = understanding.business_rules[0].title
                rule_1_desc = understanding.business_rules[0].description or rule_1_desc
            if len(understanding.business_rules) >= 2:
                rule_2_title = understanding.business_rules[1].title
                rule_2_desc = understanding.business_rules[1].description or rule_2_desc

        # Build clean nominal payload
        nominal_payload: dict[str, Any] = {
            "entity": primary_entity,
            "status": "active",
            "score_or_amount": 100.0,
            "timestamp": "2026-01-15T10:00:00Z",
        }
        if understanding and understanding.inputs:
            for idx, inp in enumerate(understanding.inputs[:4]):
                field_slug = "".join(c if c.isalnum() else "_" for c in inp.title.lower()).strip("_")
                nominal_payload[field_slug or f"field_{idx}"] = f"Sample {inp.title}"

        # If workflow has CSV ingest node, generate domain CSV string matching extract columns
        has_csv = any(n.type == "ingest.read_csv" for n in workflow.nodes)
        date_col, amount_col, category_col, _ = cls._extract_workflow_columns(workflow)
        csv_header = f"{date_col},{amount_col},{category_col}"
        clean_csv = (
            f"{csv_header}\n"
            f"2026-01-15,100.00,Sample\n"
            f"2026-01-20,250.00,Sample\n"
        )
        if has_csv:
            nominal_payload["file"] = clean_csv
            nominal_payload["file_in"] = clean_csv

        # Find nodes for failure assertions
        req_node_id = next((n.id for n in workflow.nodes if n.type == "validate.required_fields"), None)
        filter_node_id = next((n.id for n in workflow.nodes if n.type == "transform.filter"), None)
        read_node_id = next((n.id for n in workflow.nodes if n.type == "ingest.read_csv"), None)

        tests: list[TestCase] = []

        # 1. Happy Path
        tests.append(
            TestCase(
                id=f"test-{primary_entity.lower().replace(' ', '-')}-happy-path",
                name=f"Happy Path: Nominal {app_name[:36]} Processing",
                description=f"Validates complete workflow execution for '{app_name}' from input ingestion through final reporting.",
                category=TestCaseCategory.HAPPY_PATH,
                input_data=dict(nominal_payload),
                expected_output={"status": "success", "total_revenue": 350.0 if has_csv else None},
                expect_failure=False,
            )
        )

        # 2. Business Rule 1
        rule_payload = dict(nominal_payload)
        if has_csv:
            rule_payload["file"] = f"{csv_header}\n2026-01-15,-50.00,Sample\n"
            rule_payload["file_in"] = rule_payload["file"]
        tests.append(
            TestCase(
                id="test-domain-business-rule-boundary",
                name=f"Business Rule Boundary: {rule_1_title[:45]}",
                description=f"Verifies business rule enforcement: {rule_1_desc}",
                category=TestCaseCategory.EDGE_CASE,
                input_data=rule_payload,
                expected_output={"rule_verified": rule_1_title, "valid_rows_count": 0 if has_csv else 1},
                expect_failure=False,
                expected_failure_node=filter_node_id,
                remediation_hint=f"Verify domain logic enforces business rule '{rule_1_title}'.",
            )
        )

        # 3. Business Rule 2 / Deduplication
        dup_payload = dict(nominal_payload)
        if has_csv:
            dup_payload["file"] = f"{csv_header}\n2026-01-15,100.00,Sample\n2026-01-15,100.00,Sample\n"
            dup_payload["file_in"] = dup_payload["file"]
        tests.append(
            TestCase(
                id="test-domain-duplicate-or-boundary",
                name=f"Idempotency Gate: {rule_2_title[:45]}",
                description=f"Verifies state consistency and idempotency: {rule_2_desc}",
                category=TestCaseCategory.EDGE_CASE,
                input_data=dup_payload,
                expected_output={"idempotent": True, "total_revenue": 200.0 if has_csv else None},
                expect_failure=False,
                remediation_hint=f"Ensure system maintains idempotency for '{rule_2_title}'.",
            )
        )

        # 4. Schema Gate: Missing Identifier / Mandatory Field
        missing_payload = dict(nominal_payload)
        if has_csv:
            missing_payload["file"] = f"{date_col},{category_col}\n2026-01-15,Sample\n"
            missing_payload["file_in"] = missing_payload["file"]
        else:
            missing_payload.pop("entity", None)
            missing_payload.pop("timestamp", None)
        tests.append(
            TestCase(
                id="test-domain-schema-missing-field",
                name=f"Schema Gate: Missing Mandatory {primary_entity[:30]} Identifier",
                description="Asserts that submissions missing required schema fields are quarantined at ingestion.",
                category=TestCaseCategory.EDGE_CASE,
                input_data=missing_payload,
                expected_output={"missing_column": amount_col if has_csv else "entity"},
                expect_failure=True,
                expected_failure_node=req_node_id,
                remediation_hint="Validate presence of mandatory fields prior to downstream execution.",
            )
        )

        # 5. Type Coercion / Extreme Value
        coercion_payload = dict(nominal_payload)
        if has_csv:
            coercion_payload["file"] = f"{csv_header}\n2026-01-15,999999.00,Outlier\n"
            coercion_payload["file_in"] = coercion_payload["file"]
        else:
            coercion_payload["score_or_amount"] = "999999.00"
        tests.append(
            TestCase(
                id="test-domain-type-coercion-extreme",
                name="Type Coercion & Outlier Boundary: Extreme Numeric Scale",
                description="Verifies the engine safely parses large domain values without numerical overflow.",
                category=TestCaseCategory.EDGE_CASE,
                input_data=coercion_payload,
                expected_output={"total_revenue": 999999.0 if has_csv else None},
                expect_failure=False,
            )
        )

        # 6. Zero-Record / Empty State
        empty_payload: dict[str, Any] = {"records": [], "file": "", "file_in": ""}
        tests.append(
            TestCase(
                id="test-domain-empty-input",
                name=f"Zero-State Boundary: Empty {app_name[:32]} Batch",
                description="Confirms pipeline cleanly handles empty or zero-row inputs without throwing unhandled exceptions.",
                category=TestCaseCategory.EDGE_CASE,
                input_data=empty_payload,
                expected_output={"valid_rows_count": 0, "empty": True},
                expect_failure=True,
                expected_failure_node=read_node_id,
                remediation_hint="Ensure pipeline handles empty input gracefully.",
            )
        )

        return tests

    @classmethod
    def generate_suite(
        cls,
        workflow: WorkflowSpec,
        sample_csv: Optional[str] = None,
        prompt: Optional[str] = None,
        understanding: Optional[ProductUnderstanding] = None,
        provider: Optional[ModelProvider] = None,
    ) -> list[TestCase]:
        # 1. Attempt dynamic generation using Google Gemini if provider is available
        if provider is not None and not isinstance(provider, MockProvider):
            try:
                gemini_tests = cls._generate_with_gemini(
                    workflow=workflow,
                    prompt=prompt,
                    understanding=understanding,
                    provider=provider,
                )
                if gemini_tests and len(gemini_tests) >= 3:
                    return gemini_tests
            except Exception:
                pass

        # 2. Check if a live GeminiProvider can be instantiated via settings
        from apps.api.config import settings
        import os

        api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY", "")
        if api_key and not isinstance(provider, MockProvider) and (prompt or understanding):
            try:
                from engine.compiler.providers import GeminiProvider

                g_provider = GeminiProvider(api_key=api_key)
                gemini_tests = cls._generate_with_gemini(
                    workflow=workflow,
                    prompt=prompt,
                    understanding=understanding,
                    provider=g_provider,
                )
                if gemini_tests and len(gemini_tests) >= 3:
                    return gemini_tests
            except Exception:
                pass

        # 3. If prompt or understanding is provided for a user app, build bespoke domain tests
        if prompt or understanding:
            return cls._build_bespoke_domain_suite(
                workflow=workflow,
                prompt=prompt,
                understanding=understanding,
            )

        # 4. Domain-parameterized verification suite matching the workflow DAG and schema
        return cls._generate_canonical_suite(workflow, sample_csv)
