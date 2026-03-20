"""ETL pipeline orchestrator for Let's Go Dex.

Phases:
    1. Init: database schema, pgvector extension, reference data
    2. Extract/Load: CSV reference data (pokemon, moves, types)
    3. Enrich: PokeAPI (stats, sprites, species data)
    4. Extract: Pokepedia scraping (LGPE move learnsets)
    5. Transform: inherit previous evolution moves
    6. Transform: inherit Mega Pokemon moves
    7a. Enrich: Pokemon descriptions from PokeAPI (fallback)
    7b. Enrich: Scrape Pokepedia for LGPE descriptions (preferred)
    8. Index: document chunks for RAG vector search
    9. Generate: TTS audio batch for all descriptions
"""

import time


def run_phase(phase_num: int, description: str, func, *args, **kwargs):
    """Execute an ETL phase with timing and error handling."""
    print(f"\n{'=' * 70}")
    print(f"PHASE {phase_num}: {description}")
    print(f"{'=' * 70}")
    start = time.time()
    try:
        func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"[OK] Phase {phase_num} completed in {elapsed:.1f}s")
    except Exception as e:
        print(f"[ERROR] Phase {phase_num} failed: {e}")
        raise


def run_pipeline():
    """Execute the full ETL pipeline."""
    print("\n" + "=" * 70)
    print("LET'S GO DEX — ETL PIPELINE")
    print("=" * 70)

    start_total = time.time()

    # Phase 1: Init DB
    from etl.scripts.etl_init_db import run as init_db
    run_phase(1, "Init database schema & pgvector extension", init_db)

    # Phase 2: Load CSV
    from etl.scripts.etl_load_csv import run as load_csv
    run_phase(2, "Load CSV reference data", load_csv)

    # Phase 3: Enrich from PokeAPI
    from etl.scripts.etl_enrich_pokeapi import run as enrich_pokeapi
    run_phase(3, "Enrich from PokeAPI", enrich_pokeapi)

    # Phase 4: Scrape Pokepedia
    from etl.scripts.etl_scrape_pokepedia import run as scrape_pokepedia
    run_phase(4, "Scrape Pokepedia (LGPE moves)", scrape_pokepedia)

    # Phase 5: Inherit previous evolution moves
    from etl.scripts.etl_previous_evolution import run as previous_evo
    run_phase(5, "Inherit previous evolution moves", previous_evo)

    # Phase 6: Post-process (Mega forms)
    from etl.scripts.etl_post_process import run as post_process
    run_phase(6, "Post-process Mega forms", post_process)

    # Phase 7a: Fetch descriptions from PokeAPI (fallback)
    from etl.scripts.etl_descriptions import run as gen_descriptions
    run_phase(7, "Fetch Pokemon descriptions from PokeAPI", gen_descriptions)

    # Phase 7b: Scrape Pokepedia for LGPE-specific descriptions (overrides 7a)
    from etl.scripts.etl_scrape_descriptions import run as scrape_descriptions
    run_phase(7.5, "Scrape Pokepedia for LGPE descriptions", scrape_descriptions)

    # Phase 8: Index documents for RAG
    from etl.scripts.etl_index_documents import run as index_docs
    run_phase(8, "Index documents for RAG vector search", index_docs)

    # Phase 9: Batch-generate TTS audio
    from etl.scripts.etl_tts_batch import run as tts_batch
    run_phase(9, "Batch-generate TTS audio", tts_batch)

    elapsed_total = time.time() - start_total
    print(f"\n{'=' * 70}")
    print(f"PIPELINE COMPLETE — {elapsed_total:.1f}s total")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    run_pipeline()
