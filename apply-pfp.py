import re
from pathlib import Path

path = Path("mesa-26.3.1/src/amd/vulkan/radv_cs.c")
source = path.read_text()
pattern = re.compile(r"(void\s+radv_cs_emit_cache_flush\s*\([^)]*\)\s*\{)")
matches = list(pattern.finditer(source))

if len(matches) != 1:
    raise SystemExit(f"Expected exactly one function definition, found {len(matches)}. No changes made.")

position = matches[0].end()
if "Restore PFP_SYNC_ME" in source[position:position + 1200]:
    raise SystemExit("Patch already exists.")

patch = (
    "   /* Restore PFP_SYNC_ME for RDNA 2 cache-flush synchronization. */\n"
    "   if (cs->hw_ip == AMD_IP_GFX &&\n"
    "       (flush_bits & (AC_BARRIER_SYNC_AND_INV_CB | AC_BARRIER_SYNC_AND_INV_DB |\n"
    "                      AC_BARRIER_SYNC_VS | AC_BARRIER_SYNC_PS |\n"
    "                      AC_BARRIER_SYNC_CS)))\n"
    "      flush_bits |= AC_BARRIER_PFP_SYNC_ME;\n\n"
)

path.write_text(source[:position] + patch + source[position:])
print("PFP_SYNC_ME patch applied successfully.")
