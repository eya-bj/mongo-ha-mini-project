/*
 * Mini-project ADM 2026-2027
 * Part 3 - Company Data Analysis
 * Database: companies_db
 * Collection: companies
 */

const database = db.getSiblingDB("companies_db");
const companies = database.getCollection("companies");

// Q1 - List all company names
print("\nQ1 - Company names");

companies.find(
    {},
    { _id: 0, name: 1 }
).forEach(doc => printjson(doc));

// Q2 - Count all companies
print("\nQ2 - Total number of companies");
print(companies.countDocuments({}));

// Q3 - Companies founded after 2010
print("\nQ3 - Companies founded after 2010");

companies.find({
    founded_year: { $gt: 2010 }
}).forEach(doc => printjson(doc));

// Q4 - Companies with a non-empty blog URL
print("\nQ4 - Companies with a blog");

companies.find(
    { blog_url: { $type: "string", $regex: /\S/ } },
    { _id: 0, name: 1, blog_url: 1 }
).forEach(doc => printjson(doc));

// Q5 - Count companies by business category
print("\nQ5 - Companies by category");

companies.aggregate([
    { $group: {
        _id: "$category_code",
        count: { $sum: 1 }
    }},
    { $sort: { count: -1 } }
]).forEach(doc => printjson(doc));

// Q6 - Filter companies by city or country
print("\nQ6a - Companies in San Francisco");

companies.find(
    { "offices.city": "San Francisco" },
    { _id: 0, name: 1, "offices.city": 1 }
).forEach(doc => printjson(doc));

print("\nQ6b - Companies in USA");

companies.find(
    { "offices.country_code": "USA" },
    { _id: 0, name: 1, "offices.country_code": 1 }
).forEach(doc => printjson(doc));

// Q7 - Companies with more than 500 employees
print("\nQ7 - Companies with more than 500 employees");

companies.find(
    { number_of_employees: { $gt: 500 } },
    { _id: 0, name: 1, number_of_employees: 1 }
).sort({
    number_of_employees: -1
}).forEach(doc => printjson(doc));

// Q8 - Companies with multiple active founders
print("\nQ8 - Companies with multiple active founders");

companies.aggregate([
    {
        $project: {
            _id: 0,
            name: 1,
            active_founders: {
                $filter: {
                    input: { $ifNull: ["$relationships", []] },
                    as: "r",
                    cond: {
                        $and: [
                            { $eq: ["$$r.is_past", false] },
                            {
                                $regexMatch: {
                                    input: { $ifNull: ["$$r.title", ""] },
                                    regex: /\bfounder\b/i
                                }
                            }
                        ]
                    }
                }
            }
        }
    },
    {
        $match: {
            "active_founders.1": { $exists: true }
        }
    }
]).forEach(doc => printjson(doc));

// Q9 - Companies that have raised funds
print("\nQ9 - Companies that have raised funds");

companies.find(
    {
        total_money_raised: {
            $type: "string",
            $nin: ["$0", "0"],
            $regex: /\S/
        }
    },
    {
        _id: 0,
        name: 1,
        total_money_raised: 1
    }
).forEach(doc => printjson(doc));

// Q10 - Companies with declared competitors
print("\nQ10 - Companies with declared competitors");

companies.find(
    { "competitions.0": { $exists: true } },
    { _id: 0, name: 1, competitions: 1 }
).forEach(doc => printjson(doc));


// Q11 - Retrieve company milestones
print("\nQ11 - Zoho milestones");

companies.find(
    { name: "Zoho" },
    { _id: 0, name: 1, milestones: 1 }
).forEach(doc => printjson(doc));

// Q12 - Companies by founding year
print("\nQ12 - Companies by founding year");

companies.aggregate([
    { $match: { founded_year: { $type: "number" } } },
    { $group: {
        _id: "$founded_year",
        count: { $sum: 1 }
    }},
    { $sort: { _id: 1 } }
]).forEach(doc => printjson(doc));

// Q13 - Average number of employees by category
print("\nQ13 - Average employees by category");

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
        average_employees: { $round: ["$average_employees", 2] }
    }},
    { $sort: { average_employees: -1 } }
]).forEach(doc => printjson(doc));

// Q14 - Companies with more than one acquisition
print("\nQ14 - Companies with multiple acquisitions");

companies.find(
    { "acquisitions.1": { $exists: true } },
    { _id: 0, name: 1, acquisitions: 1 }
).forEach(doc => printjson(doc));

// Q15 - Companies with funding exceeding 10 million USD
print("\nQ15 - Companies with funding over 10 million USD");

companies.aggregate([
    {
        $match: {
            total_money_raised: {
                $type: "string",
                $regex: /^\$\d+(\.\d+)?[kKmMbB]?$/
            }
        }
    },
    {
        $addFields: {
            funding_parts: {
                $regexFind: {
                    input: "$total_money_raised",
                    regex: /^\$(\d+(?:\.\d+)?)([kKmMbB]?)$/
                }
            }
        }
    },
    {
        $addFields: {
            funding_usd: {
                $multiply: [
                    {
                        $toDouble: {
                            $arrayElemAt: ["$funding_parts.captures", 0]
                        }
                    },
                    {
                        $switch: {
                            branches: [
                                {
                                    case: { $in: [
                                        { $arrayElemAt: ["$funding_parts.captures", 1] },
                                        ["k", "K"]
                                    ]},
                                    then: 1000
                                },
                                {
                                    case: { $in: [
                                        { $arrayElemAt: ["$funding_parts.captures", 1] },
                                        ["m", "M"]
                                    ]},
                                    then: 1000000
                                },
                                {
                                    case: { $in: [
                                        { $arrayElemAt: ["$funding_parts.captures", 1] },
                                        ["b", "B"]
                                    ]},
                                    then: 1000000000
                                }
                            ],
                            default: 1
                        }
                    }
                ]
            }
        }
    },
    { $match: { funding_usd: { $gt: 10000000 } } },
    { $project: {
        _id: 0,
        name: 1,
        total_money_raised: 1,
        funding_usd: 1
    }},
    { $sort: { funding_usd: -1 } }
]).forEach(doc => printjson(doc));

// Q16 - Company collaborators and their positions
print("\nQ16 - Zoho collaborators");

companies.aggregate([
    { $match: { name: "Zoho" } },
    { $unwind: "$relationships" },
    { $project: {
        _id: 0,
        company: "$name",
        first_name: "$relationships.person.first_name",
        last_name: "$relationships.person.last_name",
        position: "$relationships.title"
    }}
]).forEach(doc => printjson(doc));

// Q17 - Companies with at least one listed product
print("\nQ17 - Companies with products");

companies.find(
    { "products.0": { $exists: true } },
    { _id: 0, name: 1, products: 1 }
).forEach(doc => printjson(doc));

// Q18 - Companies with milestones in 2008
print("\nQ18 - Companies with milestones in 2008");

companies.aggregate([
    { $match: { "milestones.stoned_year": 2008 } },
    { $project: {
        _id: 0,
        name: 1,
        milestones: {
            $filter: {
                input: "$milestones",
                as: "m",
                cond: { $eq: ["$$m.stoned_year", 2008] }
            }
        }
    }}
]).forEach(doc => printjson(doc));

// Q19 - Data quality audit
print("\nQ19 - Data quality audit");

// Q19a - Missing values
print("\nQ19a - Documents with missing values");

print(companies.countDocuments({
    $or: [
        { name: null },
        { name: /^\s*$/ },
        { category_code: null },
        { category_code: /^\s*$/ },
        { founded_year: null },
        { number_of_employees: null }
    ]
}));

// Q19b - Incorrect data types
print("\nQ19b - Documents with incorrect data types");

print(companies.countDocuments({
    $or: [
        { founded_year: {
            $ne: null,
            $not: { $type: "number" }
        }},
        { number_of_employees: {
            $ne: null,
            $not: { $type: "number" }
        }}
    ]
}));

// Q19c - Potential duplicates
print("\nQ19c - Potential duplicate companies");

companies.aggregate([
    { $match: {
        name: { $type: "string", $regex: /\S/ }
    }},
    { $group: {
        _id: {
            $toLower: { $trim: { input: "$name" } }
        },
        count: { $sum: 1 }
    }},
    { $match: { count: { $gt: 1 } } },
    { $sort: { count: -1 } }
]).forEach(doc => printjson(doc));