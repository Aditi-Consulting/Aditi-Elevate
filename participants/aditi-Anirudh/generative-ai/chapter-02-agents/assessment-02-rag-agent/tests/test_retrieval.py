
from rag.services.rag_pipeline import retrieve_context


def test_retrieval_for_user(user_id, query):
    result = retrieve_context(
        user_id=user_id,
        query=query,
        top_k=5,
    )

    print("\nRETRIEVED CHUNKS:", len(result["chunks"]))

    for chunk in result["chunks"]:
        print("-" * 60)
        print(chunk["content"])
        print("Distance:", chunk["distance"])

    print("\nCONTEXT:")
    print(result["context"])

    return result


if __name__ == "__main__":

    # Replace with the actual ID from your users table.
    actual_user_id = "'14107446-6d78-4f85-b869-d2c5027f792"

    test_retrieval_for_user(
        user_id=actual_user_id,
        query="What is an agent harness?",
    )
