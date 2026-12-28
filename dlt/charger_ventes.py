import dlt
import pyarrow as pa
from pyarrow import csv


@dlt.resource(name="ventes", write_disposition="append", primary_key="vente_id")
def lire_ventes(memoire=dlt.sources.incremental("vente_id", initial_value=0)):
    for lot in csv.open_csv("/donnees/ventes.csv"):
        yield pa.Table.from_batches([lot])


chargement = dlt.pipeline(
    pipeline_name="charger_ventes",
    destination="clickhouse",
    dataset_name="brut",
)

print(chargement.run(lire_ventes()))
print("Lignes chargées :", chargement.last_trace.last_normalize_info.row_counts.get("ventes", 0))