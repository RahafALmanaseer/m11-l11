"""RAG smoke evaluator -- 3 pre-shipped questions, binary PASS/FAIL per question."""

import json
import os
import sys
import httpx

API_URL = os.environ.get("API_URL", "http://localhost:8000")

def score_grounding(response: dict, candidate_ids: set) -> bool:
    """Return True iff `response` is grounded per the Lab smoke methodology."""
    citations = response.get("citations", [])
    
    # (a) at least one citation is present
    if not citations:
        return False
        
    # (b) every cited chunk_id is in the candidate set
    for citation in citations:
        if citation.get("chunk_id") not in candidate_ids:
            return False
            
    return True

def evaluate_question(question: dict) -> bool:
    """Issue one POST /rag/answer; return True iff the response is grounded."""
    # POST to /rag/answer with the question + k from the fixture
    # Using a generous timeout (15s) as requested for cold-cache scenarios
    response = httpx.post(f"{API_URL}/rag/answer", json=question, timeout=15.0)
    response.raise_for_status()
    data = response.json()
    
    # Read the candidate set from the response body's `retrieved` field
    retrieved = data.get("retrieved", [])
    candidate_ids = {item["chunk_id"] for item in retrieved}
    
    # Call score_grounding with the response body and the set of candidates
    return score_grounding(data, candidate_ids)

def main() -> int:
    """Iterate the three smoke questions, print PASS/FAIL, return 0 iff all PASS."""
    fixture_path = os.path.join(os.path.dirname(__file__), "data", "rag_smoke.json")
    with open(fixture_path) as fh:
        questions = json.load(fh)

    all_passed = True
    for q in questions:
        # Call evaluate_question on each
        if evaluate_question(q):
            print(f"PASS: {q.get('question')}")
        else:
            print(f"FAIL: {q.get('question')}")
            all_passed = False
            
    # return 0 iff every question is grounded, else 1
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())