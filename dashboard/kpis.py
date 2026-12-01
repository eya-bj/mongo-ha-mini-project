"""Read-only translations of the queries in queries/kpi-queries.js."""

from pymongo import DESCENDING


NON_EMPTY_TEXT = {"$type": "string", "$regex": r"\S"}
VALID_EMPLOYEES = {"$type": "number", "$gte": 0}

COMPANIES_BY_SECTOR = [
    {"$group": {"_id": "$category_code", "count": {"$sum": 1}}},
    {"$project": {"_id": 0, "category": {"$ifNull": ["$_id", "Unknown"]}, "count": 1}},
    {"$sort": {"count": -1}},
]

AVERAGE_EMPLOYEES_BY_SECTOR = [
    {"$match": {"category_code": NON_EMPTY_TEXT, "number_of_employees": VALID_EMPLOYEES}},
    {"$group": {"_id": "$category_code", "average_employees": {"$avg": "$number_of_employees"}}},
    {"$project": {"_id": 0, "category": "$_id", "average_employees": {"$round": ["$average_employees", 2]}}},
    {"$sort": {"average_employees": -1}},
]

OFFICES_BY_COUNTRY = [
    {"$unwind": "$offices"},
    {"$match": {"offices.country_code": NON_EMPTY_TEXT}},
    {"$group": {"_id": "$offices.country_code", "office_count": {"$sum": 1}}},
    {"$project": {"_id": 0, "country": "$_id", "office_count": 1}},
    {"$sort": {"office_count": -1}},
]

OFFICES_BY_CITY = [
    {"$unwind": "$offices"},
    {"$match": {"offices.city": NON_EMPTY_TEXT, "offices.country_code": NON_EMPTY_TEXT}},
    {"$group": {"_id": {"city": "$offices.city", "country": "$offices.country_code"}, "office_count": {"$sum": 1}}},
    {"$project": {"_id": 0, "city": "$_id.city", "country": "$_id.country", "office_count": 1}},
    {"$sort": {"office_count": -1}},
]


def read_kpis(companies):
    total = companies.count_documents({})
    with_blog = companies.count_documents({"blog_url": NON_EMPTY_TEXT}) if total else 0
    blog_ratio = with_blog / total if total else 0

    return {
        "total_companies": total,
        "by_sector": list(companies.aggregate(COMPANIES_BY_SECTOR)),
        "average_employees": list(companies.aggregate(AVERAGE_EMPLOYEES_BY_SECTOR)),
        "top_employers": list(
            companies.find(
                {"number_of_employees": VALID_EMPLOYEES},
                {"_id": 0, "name": 1, "number_of_employees": 1},
            ).sort([("number_of_employees", DESCENDING), ("name", 1)]).limit(5)
        ),
        "with_blog": with_blog,
        "without_blog": total - with_blog,
        "blog_ratio": blog_ratio,
        "blog_percentage": round(blog_ratio * 100, 2),
        "offices_by_country": list(companies.aggregate(OFFICES_BY_COUNTRY)),
        "offices_by_city": list(companies.aggregate(OFFICES_BY_CITY)),
    }
