"""List the trope<->work example edges of a trope."""
import pytvtropes

trope = pytvtropes.get_trope("ChekhovsGun")
print(f"{len(trope.examples)} examples across {len(trope.media_types)} media types")
for ex in trope.examples[:10]:
    print(f"  [{ex.media}] {ex.work_id} - {ex.work_title}")
