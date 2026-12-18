from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Bottle Guard server is running"}