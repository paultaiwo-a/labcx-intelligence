"""Basic checks on the survey data and the comment coder."""

import pandas as pd
import pytest

from src.analysis import nps
from src.code_comments import THEMES, code_comments, code_sentiment, code_theme
from src.ingest_qualtrics import AREAS, load_survey
from src.quality_flags import add_quality_flags


@pytest.fixture(scope="module")
def survey():
    return add_quality_flags(load_survey())


def test_scores_in_range(survey):
    assert survey["nps"].dropna().between(0, 10).all()
    for col in ["csat", "buy_again", "ease", *AREAS.values()]:
        assert survey[col].dropna().between(1, 5).all()


def test_response_ids_unique(survey):
    assert survey["response_id"].is_unique


def test_partials_excluded(survey):
    assert survey.loc[survey["partial"], "exclude"].all()


def test_nps_formula():
    assert nps(pd.Series([10, 9, 8, 7, 0])) == pytest.approx(20.0)


def test_every_comment_gets_a_known_theme(survey):
    comments = code_comments(survey)
    assert set(comments["theme"]).issubset(THEMES)


@pytest.mark.parametrize(
    "text, theme",
    [
        ("Vials from the last order had cracked caps.", "Product quality and reliability"),
        ("Firmware update broke our method files.", "Software and firmware"),
        ("Had to escalate twice before reaching someone who understood the instrument.", "Technical support expertise"),
        ("Waited 9 days for a reply on a simple question.", "Speed of response"),
        ("Different reps gave me different answers about the same order.", "Communication and updates"),
        ("Shipment arrived damaged and the replacement was slow.", "Ordering and delivery"),
        ("Contract pricing isn't applied when I order online.", "Pricing and value"),
        ("Product pages don't show stock or lead time.", "Website and documentation"),
        ("The engineer replaced the wrong part and had to come back.", "Service and repair"),
    ],
)
def test_codebook_examples(text, theme):
    assert code_theme(text) == theme


def test_sentiment_ignores_stock_openers():
    assert code_sentiment("Overall great. Waited 9 days for a reply on a simple question.") == "negative"
    assert code_sentiment("Generally good, but a batch of columns gave inconsistent retention times.") == "negative"
    assert code_sentiment("Happy customer. Very consistent consumables, batch after batch.") == "positive"
