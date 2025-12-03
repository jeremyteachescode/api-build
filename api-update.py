import time
import asyncio
import random
from typing import List, Dict, Any

# --- Mock Database Simulation ---
# Simulates the latency associated with querying a very large table.
# Original implementation (synchronous)
def _simulate_slow_db_query(inspection_id: int) -> List[Dict[str, Any]]:
    """Simulates the old, inefficient, synchronous database call."""
    print(f"[{time.time():.2f}] DB START: Fetching all defect metadata for {inspection_id} synchronously...")
    # This delay simulates a missing index or inefficient query execution on a huge table.
    time.sleep(random.uniform(10.0, 15.0))
    print(f"[{time.time():.2f}] DB END: Data retrieved.")
    return [
        {"defect_id": i, "severity": random.randint(1, 5), "location": f"Pipe Segment {i}", "notes": "Corrosion observed."}
        for i in range(100)
    ]

# Optimized implementation (asynchronous & index-optimized)
async def _simulate_optimized_db_query(inspection_id: int) -> List[Dict[str, Any]]:
    """Simulates the new, fast, asynchronous, and index-optimized database call."""
    print(f"[{time.time():.2f}] DB ASYNC START: Fetching optimized metadata for {inspection_id}...")
    # This delay simulates a fast, indexed query result (meeting the <200ms standard).
    await asyncio.sleep(random.uniform(0.05, 0.15))
    print(f"[{time.time():.2f}] DB ASYNC END: Optimized data retrieved (fast).")
    # Crucially, this might return only the necessary high-level summary metadata, not the raw, large array.
    return [
        {"defect_id": i, "severity": random.randint(1, 5), "location": f"Pipe Segment {i}"}
        for i in range(10) # Only fetch key summaries, not the full 100+ detailed entries
    ]
# --- API Endpoint Logic Simulation ---

async def get_inspection_summary_v1(inspection_id: int):
    """
    Simulates the problematic V1.0 endpoint (before Case 001021 fix).
    Uses the slow synchronous DB call, causing the 15+ second latency.
    """
    print("\n--- Running V1.0 (Pre-Fix) Simulation ---")
    start_time = time.time()
    try:
        # Step 1: Inefficient synchronous data retrieval
        defect_data = _simulate_slow_db_query(inspection_id)
        
        # Step 2: (Fast) Serialization of data into JSON structure
        summary = {
            "inspection_id": inspection_id,
            "status": "Ready",
            "high_priority_defects_count": sum(1 for d in defect_data if d['severity'] >= 4),
            # This is the serialization step that was being bottlenecked by Step 1
            "metadata_summary_count": len(defect_data)
        }
        
        end_time = time.time()
        print(f"V1.0 TOTAL TIME: {end_time - start_time:.2f} seconds.")
        # print(f"Summary: {summary}")
        return summary
    except Exception as e:
        print(f"Error in V1.0: {e}")
        return None


async def get_inspection_summary_v2_optimized(inspection_id: int):
    """
    Simulates the optimized V2.0 endpoint (after Case 001021 fix).
    Uses the fast asynchronous and index-optimized query, meeting the 200ms SLO.
    """
    print("\n--- Running V2.0 (Post-Fix) Optimization Simulation ---")
    start_time = time.time()
    try:
        # Step 1 (FIXED): Optimized asynchronous data retrieval
        # The database query is now optimized (indexed) AND run non-blocking.
        defect_data = await _simulate_optimized_db_query(inspection_id)
        
        # Step 2: (Fast) Serialization of data into JSON structure
        summary = {
            "inspection_id": inspection_id,
            "status": "Ready_Optimized",
            "high_priority_defects_count": sum(1 for d in defect_data if d['severity'] >= 4),
            "metadata_summary_count": len(defect_data),
            "performance_slo_met": True
        }

        end_time = time.time()
        print(f"V2.0 TOTAL TIME: {end_time - start_time:.2f} seconds.")
        # print(f"Summary: {summary}")
        return summary
    except Exception as e:
        print(f"Error in V2.0: {e}")
        return None

# --- Execution ---
async def main():
    inspection_id = 94002
    print("--- Simulating Case 001021 Latency Issue (V1.0) ---")
    await get_inspection_summary_v1(inspection_id)

    print("\n" + "="*50 + "\n")

    print("--- Simulating Fix Implementation (V2.0 Optimization) ---")
    await get_inspection_summary_v2_optimized(inspection_id)

if __name__ == "__main__":
    # Note: Running synchronous functions inside an async wrapper for demonstration purposes
    # The V1.0 function will block the asyncio event loop entirely during its slow operation.
    # In a real API, the V1.0 synchronous call would block the main thread/worker pool.
    asyncio.run(main())
