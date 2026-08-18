from lakehouse_demo.pipeline import run


def test_pipeline_end_to_end(tmp_path):
    results = run(output_dir=str(tmp_path), n_orders=30, seed=5)

    assert (tmp_path / "bronze.parquet").exists()
    assert (tmp_path / "silver.parquet").exists()
    assert (tmp_path / "gold.parquet").exists()

    assert len(results["silver"]) <= len(results["bronze"])
    assert len(results["gold"]) > 0
