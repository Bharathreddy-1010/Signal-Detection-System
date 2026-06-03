"""Keyword dictionaries and scoring weights for mass hiring signals."""

HIRING_KEYWORDS: dict[str, int] = {
    "hiring": 14,
    "hire": 10,
    "hires": 10,
    "recruitment": 12,
    "recruiting": 12,
    "jobs": 8,
    "job openings": 10,
    "vacancies": 8,
    "expansion": 12,
    "expand": 10,
    "scale up": 14,
    "scale-up": 14,
    "scaling": 10,
    "engineering hiring": 18,
    "campus drive": 18,
    "campus recruitment": 18,
    "walk-in drive": 15,
    "talent acquisition": 12,
}

STRONG_SIGNAL_PHRASES: dict[str, int] = {
    "plans to hire": 22,
    "will hire": 22,
    "to hire": 16,
    "create jobs": 18,
    "new jobs": 16,
    "add jobs": 16,
    "workforce expansion": 20,
    "hiring spree": 22,
    "mass hiring": 24,
    "large-scale hiring": 24,
}

NOISE_PHRASES: dict[str, int] = {
    "hiring freeze": -30,
    "layoffs": -24,
    "layoff": -24,
    "job cuts": -24,
    "cuts jobs": -24,
    "fraud": -14,
    "scam": -14,
    "previously announced": -8,
    "rumor": -8,
}

SOURCE_BONUS_DOMAINS = {
    "prnewswire.com": 8,
    "businesswire.com": 8,
    "globenewswire.com": 8,
    "reuters.com": 8,
    "apnews.com": 7,
    "cnbc.com": 6,
    "economictimes.indiatimes.com": 6,
    "thehindubusinessline.com": 6,
    "moneycontrol.com": 5,
}
