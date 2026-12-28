from app.vector_db.chroma import idea_collection

idea_collection.add(
    ids=["idea-1"],
    documents=["An AI-powered student learning platform."]
)

print("Total ideas:", idea_collection.count())


results = idea_collection.query(
    query_texts=["AI platform for personalized student education"],
    n_results=1
)

print(results)