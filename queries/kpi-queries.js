/*
 * Mini-project ADM 2026-2027
 * Dashboard KPI Queries
 * Database: companies_db
 * Collection: companies
 */

const database = db.getSiblingDB("companies_db");
const companies = database.getCollection("companies");

// KPI 1: Total number of companies
print("\nKPI 1: Total companies");

printjson({
    total_companies: companies.countDocuments({})
});

// KPI 2: Companies by category
print("\nKPI 2: Companies by category");

companies.aggregate([
    { $group: {
        _id: "$category_code",
        count: { $sum: 1 }
    }},
    { $project: {
        _id: 0,
        category: { $ifNull: ["$_id", "Unknown"] },
        count: 1
    }},
    { $sort: { count: -1 } }
]).forEach(doc => printjson(doc));

// KPI 3: Average employees by category
print("\nKPI 3: Average employees by category");

companies.aggregate([
    { $match: {
        category_code: { $type: "string", $regex: /\S/ },
        number_of_employees: { $type: "number", $gte: 0 }
    }},
    { $group: {
        _id: "$category_code",
        average_employees: { $avg: "$number_of_employees" }
    }},
    { $project: {
        _id: 0,
        category: "$_id",
        average_employees: {
            $round: ["$average_employees", 2]
        }
    }},
    { $sort: { average_employees: -1 } }
]).forEach(doc => printjson(doc));


// KPI 4: Top 5 companies by number of employees
print("\nKPI 4: Top 5 companies");

companies.find(
    { number_of_employees: { $type: "number", $gte: 0 } },
    { _id: 0, name: 1, number_of_employees: 1 }
).sort({
    number_of_employees: -1,
    name: 1
}).limit(5).forEach(doc => printjson(doc));


// KPI 5: Companies with and without a blog
print("\nKPI 5: Digital presence");

const total = companies.countDocuments({});

const withBlog = companies.countDocuments({
    blog_url: { $type: "string", $regex: /\S/ }
});

const withoutBlog = total - withBlog;

printjson({
    total_companies: total,
    with_blog: withBlog,
    without_blog: withoutBlog,
    blog_ratio: total > 0
        ? withBlog / total : 0,
    blog_percentage: total > 0
        ? Number((withBlog / total * 100).toFixed(2))
        : 0
});

// KPI 6a: Office distribution by country
print("\nKPI 6a: Offices by country");

companies.aggregate([
    { $unwind: "$offices" },
    { $match: {
        "offices.country_code": {
            $type: "string", $regex: /\S/
        }
    }},
    { $group: {
        _id: "$offices.country_code",
        office_count: { $sum: 1 }
    }},
    { $project: {
        _id: 0,
        country: "$_id",
        office_count: 1
    }},
    { $sort: { office_count: -1 } }
]).forEach(doc => printjson(doc));

// KPI 6b: Office distribution by city
print("\nKPI 6b: Offices by city");

companies.aggregate([
    { $unwind: "$offices" },
    { $match: {
        "offices.city": {
            $type: "string", $regex: /\S/
        },
        "offices.country_code": {
            $type: "string", $regex: /\S/
        }
    }},
    { $group: {
        _id: {
            city: "$offices.city",
            country: "$offices.country_code"
        },
        office_count: { $sum: 1 }
    }},
    { $project: {
        _id: 0,
        city: "$_id.city",
        country: "$_id.country",
        office_count: 1
    }},
    { $sort: { office_count: -1 } }
]).forEach(doc => printjson(doc));

