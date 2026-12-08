import pytest
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

@pytest.fixture(scope="session")
def spark():
    return SparkSession.builder \
        .appName("Retail_ETL_QA_Automation") \
        .master("local[1]") \
        .getOrCreate()

def test_record_count_reconciliation(spark):
    source_data = [(101, "Store_A", 250.50), (102, "Store_B", 499.00), (103, "Store_A", 120.00)]
    target_data = [(101, "Store_A", 250.50), (102, "Store_B", 499.00), (103, "Store_A", 120.00)]
    columns = ["transaction_id", "store_name", "sales_amount"]

    src_df = spark.createDataFrame(source_data, columns)
    tgt_df = spark.createDataFrame(target_data, columns)

    assert src_df.count() == tgt_df.count(), "Source and Target record counts do not match!"

def test_null_and_duplicate_checks(spark):
    target_data = [(101, "Store_A", 250.50), (102, "Store_B", 499.00), (103, "Store_A", 120.00)]
    columns = ["transaction_id", "store_name", "sales_amount"]
    tgt_df = spark.createDataFrame(target_data, columns)

    null_count = tgt_df.filter(col("transaction_id").isNull()).count()
    assert null_count == 0, f"Found {null_count} NULL values in primary key column!"

    dup_count = tgt_df.groupBy("transaction_id").count().filter(col("count") > 1).count()
    assert dup_count == 0, f"Found {dup_count} duplicate transaction IDs in target!"

def test_schema_validation(spark):
    target_data = [(101, "Store_A", 250.50)]
    columns = ["transaction_id", "store_name", "sales_amount"]
    tgt_df = spark.createDataFrame(target_data, columns)

    expected_columns = ["transaction_id", "store_name", "sales_amount"]
    assert tgt_df.columns == expected_columns, "Target table schema mismatch!"
