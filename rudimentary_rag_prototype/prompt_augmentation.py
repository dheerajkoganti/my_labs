"""Augment user prompts with enterprise product context derived from products.json."""

# __future__ import annotations lets us use modern type-hint behavior even on older Python versions.
from __future__ import annotations

# argparse parses command-line arguments such as --prompt provided by the user.
import argparse
# json loads and dumps structured data stored in the products.json file.
import json
# pathlib.Path provides object-oriented filesystem paths (more readable than os.path).
from pathlib import Path
# Dict and List are used for explicit type annotations so readers know expected structures.
from typing import Dict, List

# Pre-compute the default path to products.json (same folder as this script) for easy reuse.
PRODUCTS_PATH = Path(__file__).with_name("products.json")


def load_products(path: Path = PRODUCTS_PATH) -> List[Dict[str, str]]:
    """Return the list of products from the JSON file."""
    # Start with the caller-provided path (defaults to script directory) as the initial search location.
    candidates = [path]
    # Also consider the current working directory so the script works when run from project root.
    cwd_candidate = Path.cwd() / "products.json"
    # Avoid duplicates before appending the alternate location.
    if cwd_candidate not in candidates:
        candidates.append(cwd_candidate)

    # Iterate through the candidate paths and stop once an existing file is found.
    for candidate in candidates:
        if candidate.is_file():
            path = candidate
            break
    else:
        # If no file exists, tell the user everywhere we looked to simplify debugging.
        raise FileNotFoundError(
            f"Could not find products.json. Looked in: {', '.join(str(p) for p in candidates)}"
        )

    # Open the discovered JSON file using UTF-8 encoding so Unicode product names work.
    with path.open(encoding="utf-8") as handle:
        # json.load converts the file contents into native Python objects (list/dict).
        data = json.load(handle)
    # Ensure the top-level structure is a list because downstream code expects an iterable of products.
    if not isinstance(data, list):
        raise ValueError(f"Expected a list in {path}, found {type(data).__name__}")
    return data


def normalize(text: str) -> str:
    """Normalize text by lowercasing and removing all whitespace."""
    # Lowercase everything and strip spaces so "Product A" and "producta" compare the same.
    return "".join(text.lower().split())


def find_matching_products(user_prompt: str, products: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Return products whose names appear in the user prompt, ignoring spaces/case."""
    # Normalize the entire user prompt once to avoid repeating work inside the loop.
    normalized_prompt = normalize(user_prompt)
    # Accumulate all products whose names show up anywhere in the normalized prompt.
    matches = []
    for product in products:
        # Use dict.get to safely pull the name even if the key is missing.
        name = product.get("product_name", "")
        # Append to matches when the normalized product name is a substring of the prompt.
        if name and normalize(name) in normalized_prompt:
            matches.append(product)
    return matches


def build_augmented_prompt(user_prompt: str, matches: List[Dict[str, str]]) -> str:
    """Construct the LLM-ready prompt containing enterprise context."""
    # Build a bullet list where each entry explains a matching product and its description.
    context_lines = [
        f"- {product['product_name']}: {product.get('product_description', '').strip()}"
        for product in matches
    ]
    # Join the bullet list with newlines so the LLM receives a readable context block.
    context_block = "\n".join(context_lines)
    # Compose the final instruction string that wraps context plus the customer prompt.
    return (
        "You are the virtual assistant for Contoso Enterprises. Use only the context below to answer "
        "the customer's question as it relates to the referenced products.\n\n"
        f"Product context:\n{context_block}\n\n"
        f"Customer prompt: {user_prompt}\n\n"
        "Answer:"
    )


def parse_args() -> argparse.Namespace:
    # Create an ArgumentParser so the script can accept --prompt when run non-interactively.
    parser = argparse.ArgumentParser(
        description="Augment a user prompt with enterprise product context."
    )
    # --prompt lets callers pass the customer question directly from a shell or another script.
    parser.add_argument(
        "--prompt",
        help="User prompt to evaluate. If omitted, the script will request one interactively.",
    )
    # Return the parsed arguments object so callers can read parser.prompt, etc.
    return parser.parse_args()


def main() -> None:
    """Load product data, gather a prompt, and print the augmented prompt."""
    # Load product metadata once so we can reuse it for multiple queries in a single run.
    products = load_products()
    # Parse incoming CLI arguments (or keep defaults) to know whether a prompt was provided.
    args = parse_args()
    # Use the CLI prompt if present; otherwise interactively ask the user via input().
    user_prompt = args.prompt.strip() if args.prompt else input("Enter the customer's prompt: ").strip()
    # Bail out early when there is no meaningful question to process.
    if not user_prompt:
        print("No prompt provided. Exiting.")
        return

    # Pull only the relevant products so we pass minimal, precise context to the LLM.
    matches = find_matching_products(user_prompt, products)
    # If nothing matched, nudge the user to supply more descriptive product info.
    if not matches:
        print("No matching products found in the prompt. Provide additional product details.")
        return

    # Create the final LLM-ready text and display it so the caller can forward it to their model.
    augmented_prompt = build_augmented_prompt(user_prompt, matches)
    print("\nAugmented prompt to send to the LLM:\n")
    print(augmented_prompt)


if __name__ == "__main__":
    # Running this module directly executes main(); importing it leaves main() untouched.
    main()
