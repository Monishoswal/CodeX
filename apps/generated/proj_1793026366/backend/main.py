from fastapi import FastAPI
app = FastAPI()
@app.get('/api/health')
def health(): return {'status': 'healthy'}
@app.get('/api/sales')
def list_sales(): return []
