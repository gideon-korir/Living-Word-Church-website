from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['church_db']

db.ministries.update_many(
    {},
    {
        "$set": {
            "theme": "",
            "projects": [],
            "photos": [],
            "announcements": []
        }
    }
)

print("All ministries updated with new schema fields.")