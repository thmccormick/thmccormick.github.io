"""Copy only the files served by the two web AI stories."""

import hashlib
from pathlib import Path
import sys

STORIES = (("v1", "webai"), ("v2", "webaiv2"))
PUBLIC_FILES = (
    "index.html",
    "style.css",
    "story.js",
    "data.js",
    "data/by_tld.csv",
    "data/centrality_growth_decomposition_values.csv",
    "data/centrality_prevalence.csv",
    "data/centrality_prevalence_values.csv",
    "data/domain_prevalence_values.csv",
    "data/language_prevalence.csv",
    "data/language_prevalence_endpoint_contrasts.csv",
    "data/language_prevalence_growth_periods.csv",
    "data/overall.svg",
    "data/overall_prevalence.csv",
    "data/overall_prevalence_rate_comparison.csv",
    "data/overall_prevalence_rates_by_period.csv",
    "data/provenance.json",
    "data/tables.html",
)


def copy_stories(source, website):
    revision = hashlib.sha256()
    files = {}

    for version, slug in STORIES:
        story = source / version
        if story.is_symlink() or (story / "data").is_symlink():
            raise ValueError(f"{version} must use regular directories")
        for filename in PUBLIC_FILES:
            path = story / filename
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Expected a regular file at {version}/{filename}")
            contents = path.read_bytes()
            first_line = contents.removeprefix(b"\xef\xbb\xbf").partition(b"\n")[0]
            if first_line.rstrip() == b"---":
                raise ValueError(f"Unexpected Jekyll front matter in {version}/{filename}")
            destination = Path("draft") / slug / filename
            files[destination] = contents
            revision.update(f"{destination}\n".encode())
            revision.update(hashlib.sha256(contents).digest())

    files[Path("draft/webai/revision.txt")] = (revision.hexdigest() + "\n").encode()
    for path, contents in files.items():
        destination = website / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(contents)


if __name__ == "__main__":
    copy_stories(Path(sys.argv[1]), Path(sys.argv[2]))
