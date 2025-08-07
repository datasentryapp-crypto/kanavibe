import uuid
from datetime import datetime


def question_to_dict(q):
    result = {}
    for k, v in q.__dict__.items():
        if not k.startswith('_'):
            if isinstance(v, uuid.UUID):
                result[k] = str(v)
            elif isinstance(v, datetime):
                result[k] = v.isoformat()
            elif isinstance(v, list):
                # Convert UUIDs and datetimes inside lists if any
                result[k] = [
                    str(item) if isinstance(item, uuid.UUID)
                    else item.isoformat() if isinstance(item, datetime)
                    else item
                    for item in v
                ]
            else:
                result[k] = v
    return result


def is_answer_correct(question, answer):
    """
    Check if the provided answer matches the correct answer for the question.
    """
    if not question or not question.answer:
        return False
    return question.answer.strip().lower() == answer.strip().lower()