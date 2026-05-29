"""Fetch a work page and show the tropes it references."""
import pytvtropes

work = pytvtropes.get_work("Film/Inception")
print(work.id, "|", work.media, "|", work.title)
print("trope count:", len(work.tropes))
for tid in work.tropes[:10]:
    print(" ", tid)
