from fastapi import FastAPI
from pydantic import BaseModel
import tempfile, subprocess, os
from .analyzers.repo_summary import summarize_repo

class AnalyzeReq(BaseModel):
    repo_url: str

app = FastAPI()

@app.post('/analyze')
async def analyze(req: AnalyzeReq):
    with tempfile.TemporaryDirectory() as d:
        subprocess.check_call(['git','clone','--depth','1',req.repo_url,d])
        data = summarize_repo(d)
        return { 'repo_url': req.repo_url, 'summary': data }

def run():
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=int(os.getenv('PORT', '8080')))

if __name__ == '__main__':
    run()
