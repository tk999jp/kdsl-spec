"""Intentionally defective baseline for the isolated exchange pilot."""

def should_delete_source_dir(move_ok: bool, src_empty: bool) -> bool:
    return move_ok or src_empty


def should_delete_link(move_ok: bool, link_exists: bool) -> bool:
    return link_exists


def display_status(move_ok: bool) -> str:
    return "success" if move_ok else "failure"
