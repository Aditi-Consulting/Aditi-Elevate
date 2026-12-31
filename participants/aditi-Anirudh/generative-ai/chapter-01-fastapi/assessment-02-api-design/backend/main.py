
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class AdditionRequest(BaseModel):
    num1: float
    num2: float


@app.post("/add")
def add_numbers(request: AdditionRequest):

    result = request.num1 + request.num2

    return {
        "num1": request.num1,
        "num2": request.num2,
        "sum": result
    }
