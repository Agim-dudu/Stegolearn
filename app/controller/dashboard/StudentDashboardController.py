from app.model.user import User  
from app.model.scores import Score  
from sqlalchemy import func, desc, literal_column, case
from sqlalchemy.orm import aliased
from sqlalchemy.sql import over 
from app import db

def get_user_by_id(user_id):
    user = User.query.get(user_id)
    return user

def get_top_quiz_scores_per_chapter(user_id):
    score_alias = aliased(Score)

    row_number_query = db.session.query(
        score_alias,
        func.row_number().over(
            partition_by=score_alias.chapter,
            order_by=[score_alias.value.desc(), score_alias.created_at.desc()]
        ).label("rnum")
    ).filter(
        score_alias.user_id == user_id,
        case(
            (score_alias.chapter == "Evaluasi", score_alias.score_type == "evaluasi"),
            else_=(score_alias.score_type == "quiz")
        )
    ).subquery()

    top_scores = db.session.query(Score).join(
        row_number_query,
        Score.id == row_number_query.c.id
    ).filter(
        row_number_query.c.rnum == 1
    ).all()

    return top_scores
