"""Show the related-trope cross-references from a trope's description."""
import pytvtropes

trope = pytvtropes.get_trope("RedHerring")
print(f"{trope.name} relates to:")
for rid in trope.related:
    print(" ", rid)
