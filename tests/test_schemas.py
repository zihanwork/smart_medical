"""Pydantic 模型单测，不依赖外部服务。"""
from backend.schemas import Answer, Question


def test_question_message():
    q = Question(message="头痛怎么办")
    assert q.message == "头痛怎么办"


def test_answer_message():
    a = Answer(message="建议就医")
    assert a.message == "建议就医"


def test_question_json_roundtrip():
    payload = {"message": "测试"}
    q = Question.model_validate(payload)
    assert q.model_dump() == payload
