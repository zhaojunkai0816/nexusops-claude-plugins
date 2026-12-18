#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
tree_manager.py - System tree management tool for interactive microservice division.

Manages system_tree.json which has a 4-level structure:
  System -> Subsystem (microservice) -> Domain -> Capability

Subcommands:
  show      Display the current system tree
  validate  Validate tree structure integrity
  move      Move a domain or capability to another parent
  merge     Merge multiple subsystems into one
  rename    Rename a node
  add       Add a new node
  remove    Remove a node

Path format: "SubsystemName/DomainName/CapabilityName"
  - "UserService"                          -> a subsystem
  - "UserService/AuthDomain"               -> a domain
  - "UserService/AuthDomain/LoginCapability" -> a capability
"""

import json
import sys
import os
import io
import argparse

# Fix Windows console encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


# ─── File I/O ────────────────────────────────────────────────────────────────

def load_tree(output_dir: str) -> dict:
    tree_path = os.path.join(output_dir, "system_tree.json")
    if not os.path.exists(tree_path):
        print(f"[tree] Error: system_tree.json not found in {output_dir}")
        sys.exit(1)
    with open(tree_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_tree(output_dir: str, tree: dict):
    tree_path = os.path.join(output_dir, "system_tree.json")
    with open(tree_path, "w", encoding="utf-8") as f:
        json.dump(tree, f, ensure_ascii=False, indent=2)
    print(f"[tree] Saved to {tree_path}")


# ─── Node Lookup Helpers ─────────────────────────────────────────────────────

def get_subsystems(tree: dict) -> list:
    return tree.get("system", {}).get("subsystems", [])


def find_subsystem(tree: dict, name: str):
    for sub in get_subsystems(tree):
        if sub["name"] == name:
            return sub
    return None


def find_domain(subsystem: dict, name: str):
    for domain in subsystem.get("domains", []):
        if domain["name"] == name:
            return domain
    return None


def find_capability(domain: dict, name: str):
    for cap in domain.get("capabilities", []):
        if cap["name"] == name:
            return cap
    return None


def parse_path(path: str) -> list:
    """Parse a '/'-separated path into parts."""
    return [p.strip() for p in path.strip("/").split("/") if p.strip()]


def resolve_path(tree: dict, path: str):
    """
    Resolve a path to a node and its parent context.
    Returns (node, parent, node_type) or (None, None, None) if not found.
    """
    parts = parse_path(path)
    if len(parts) == 0:
        return tree.get("system"), None, "system"
    elif len(parts) == 1:
        sub = find_subsystem(tree, parts[0])
        return sub, tree.get("system"), "subsystem"
    elif len(parts) == 2:
        sub = find_subsystem(tree, parts[0])
        if sub:
            dom = find_domain(sub, parts[1])
            return dom, sub, "domain"
        return None, None, None
    elif len(parts) == 3:
        sub = find_subsystem(tree, parts[0])
        if sub:
            dom = find_domain(sub, parts[1])
            if dom:
                cap = find_capability(dom, parts[2])
                return cap, dom, "capability"
        return None, None, None
    return None, None, None


# ─── show ─────────────────────────────────────────────────────────────────────

def cmd_show(tree: dict):
    system = tree.get("system", {})
    print(f"System: {system.get('name', '?')}")
    print(f"  {system.get('summary', '')}")
    print()

    subsystems = system.get("subsystems", [])
    for i, sub in enumerate(subsystems):
        prefix = "+-" if i < len(subsystems) - 1 else "\\-"
        branch = "| " if i < len(subsystems) - 1 else "  "
        print(f"  {prefix} [{sub.get('name', '?')}]")
        print(f"  {branch}   {sub.get('summary', '')}")

        domains = sub.get("domains", [])
        for j, dom in enumerate(domains):
            d_prefix = "+-" if j < len(domains) - 1 else "\\-"
            d_branch = "| " if j < len(domains) - 1 else "  "
            print(f"  {branch}   {d_prefix} {dom.get('name', '?')}")
            print(f"  {branch}   {d_branch}   {dom.get('summary', '')}")

            caps = dom.get("capabilities", [])
            for k, cap in enumerate(caps):
                c_prefix = "+-" if k < len(caps) - 1 else "\\-"
                print(f"  {branch}   {d_branch}   {c_prefix} {cap.get('name', '?')}: {cap.get('summary', '')}")

        print()

    total_domains = sum(len(s.get("domains", [])) for s in subsystems)
    total_caps = sum(
        len(d.get("capabilities", []))
        for s in subsystems
        for d in s.get("domains", [])
    )
    print(f"Total: {len(subsystems)} subsystems, {total_domains} domains, {total_caps} capabilities")


# ─── validate ─────────────────────────────────────────────────────────────────

def cmd_validate(tree: dict) -> list:
    errors = []
    system = tree.get("system")
    if not system:
        errors.append("Missing 'system' root key")
        return errors
    if not system.get("name"):
        errors.append("System missing 'name'")
    if not system.get("subsystems"):
        errors.append("System has no subsystems")

    sub_names = set()
    for i, sub in enumerate(system.get("subsystems", [])):
        sub_id = sub.get("name", f"[index {i}]")
        if not sub.get("name"):
            errors.append(f"Subsystem [{i}] missing 'name'")
        elif sub["name"] in sub_names:
            errors.append(f"Duplicate subsystem name: '{sub['name']}'")
        else:
            sub_names.add(sub["name"])

        if not sub.get("domains"):
            errors.append(f"Subsystem '{sub_id}' has no domains")

        dom_names = set()
        for j, dom in enumerate(sub.get("domains", [])):
            dom_id = dom.get("name", f"[index {j}]")
            if not dom.get("name"):
                errors.append(f"Domain [{j}] in '{sub_id}' missing 'name'")
            elif dom["name"] in dom_names:
                errors.append(f"Duplicate domain name '{dom['name']}' in '{sub_id}'")
            else:
                dom_names.add(dom["name"])

            if not dom.get("capabilities"):
                errors.append(f"Domain '{dom_id}' in '{sub_id}' has no capabilities")

            cap_names = set()
            for k, cap in enumerate(dom.get("capabilities", [])):
                if not cap.get("name"):
                    errors.append(f"Capability [{k}] in '{dom_id}/{sub_id}' missing 'name'")
                elif cap["name"] in cap_names:
                    errors.append(f"Duplicate capability '{cap['name']}' in '{sub_id}/{dom_id}'")
                else:
                    cap_names.add(cap["name"])

    if errors:
        print(f"[validate] Found {len(errors)} error(s):")
        for e in errors:
            print(f"  - {e}")
    else:
        print("[validate] Tree structure is valid.")
    return errors


# ─── move ─────────────────────────────────────────────────────────────────────

def cmd_move(tree: dict, source_path: str, target_parent_path: str):
    """
    Move a domain or capability to a new parent.
    - Moving a domain: source="Sub1/Domain1", target="Sub2"
    - Moving a capability: source="Sub1/Domain1/Cap1", target="Sub2/Domain2"
    """
    s_parts = parse_path(source_path)
    t_parts = parse_path(target_parent_path)

    if len(s_parts) == 2 and len(t_parts) == 1:
        # Move domain between subsystems
        src_sub = find_subsystem(tree, s_parts[0])
        tgt_sub = find_subsystem(tree, t_parts[0])
        if not src_sub:
            print(f"[move] Error: Source subsystem '{s_parts[0]}' not found")
            return False
        if not tgt_sub:
            print(f"[move] Error: Target subsystem '{t_parts[0]}' not found")
            return False

        domain = find_domain(src_sub, s_parts[1])
        if not domain:
            print(f"[move] Error: Domain '{s_parts[1]}' not found in '{s_parts[0]}'")
            return False

        src_sub["domains"].remove(domain)
        tgt_sub.setdefault("domains", []).append(domain)
        print(f"[move] Moved domain '{s_parts[1]}' from '{s_parts[0]}' to '{t_parts[0]}'")
        return True

    elif len(s_parts) == 3 and len(t_parts) == 2:
        # Move capability between domains
        src_sub = find_subsystem(tree, s_parts[0])
        if not src_sub:
            print(f"[move] Error: Source subsystem '{s_parts[0]}' not found")
            return False
        src_dom = find_domain(src_sub, s_parts[1])
        if not src_dom:
            print(f"[move] Error: Source domain '{s_parts[1]}' not found")
            return False

        tgt_sub = find_subsystem(tree, t_parts[0])
        if not tgt_sub:
            print(f"[move] Error: Target subsystem '{t_parts[0]}' not found")
            return False
        tgt_dom = find_domain(tgt_sub, t_parts[1])
        if not tgt_dom:
            print(f"[move] Error: Target domain '{t_parts[1]}' not found")
            return False

        cap = find_capability(src_dom, s_parts[2])
        if not cap:
            print(f"[move] Error: Capability '{s_parts[2]}' not found")
            return False

        src_dom["capabilities"].remove(cap)
        tgt_dom.setdefault("capabilities", []).append(cap)
        print(f"[move] Moved capability '{s_parts[2]}' to '{t_parts[0]}/{t_parts[1]}'")
        return True

    else:
        print("[move] Error: Invalid path combination.")
        print("  Move domain:     --source 'Sub1/Domain1' --target 'Sub2'")
        print("  Move capability: --source 'Sub1/Domain1/Cap1' --target 'Sub2/Domain2'")
        return False


# ─── merge ────────────────────────────────────────────────────────────────────

def cmd_merge(tree: dict, source_names: list, target_name: str, target_summary: str = ""):
    """Merge multiple subsystems into one new subsystem."""
    system = tree.get("system", {})
    subsystems = system.get("subsystems", [])

    merged_domains = []
    to_remove = []

    for name in source_names:
        sub = find_subsystem(tree, name)
        if not sub:
            print(f"[merge] Warning: Subsystem '{name}' not found, skipping")
            continue
        merged_domains.extend(sub.get("domains", []))
        to_remove.append(sub)

    if not to_remove:
        print("[merge] Error: No valid subsystems found to merge")
        return False

    # Check if target already exists (and is not one of the sources)
    existing = find_subsystem(tree, target_name)
    if existing and existing not in to_remove:
        # Merge into existing
        existing.setdefault("domains", []).extend(merged_domains)
        if target_summary:
            existing["summary"] = target_summary
    else:
        # Create new subsystem
        new_sub = {
            "name": target_name,
            "summary": target_summary or f"Merged from: {', '.join(source_names)}",
            "domains": merged_domains
        }
        subsystems.append(new_sub)

    # Remove source subsystems
    for sub in to_remove:
        if sub in subsystems:
            subsystems.remove(sub)

    print(f"[merge] Merged {[s.get('name') for s in to_remove]} into '{target_name}' ({len(merged_domains)} domains)")
    return True


# ─── rename ───────────────────────────────────────────────────────────────────

def cmd_rename(tree: dict, path: str, new_name: str):
    """Rename a node at the given path."""
    node, parent, node_type = resolve_path(tree, path)
    if not node:
        print(f"[rename] Error: Node not found at path '{path}'")
        return False

    old_name = node.get("name", "?")
    node["name"] = new_name
    print(f"[rename] Renamed {node_type} '{old_name}' to '{new_name}'")
    return True


# ─── add ──────────────────────────────────────────────────────────────────────

def cmd_add(tree: dict, parent_path: str, name: str, summary: str = ""):
    """
    Add a new child node under the given parent path.
    - parent=""              -> add subsystem
    - parent="Sub1"          -> add domain to Sub1
    - parent="Sub1/Domain1"  -> add capability to Domain1
    """
    parts = parse_path(parent_path) if parent_path else []

    if len(parts) == 0:
        # Add subsystem
        new_node = {"name": name, "summary": summary, "domains": []}
        tree["system"].setdefault("subsystems", []).append(new_node)
        print(f"[add] Added subsystem '{name}'")
        return True

    elif len(parts) == 1:
        # Add domain to subsystem
        sub = find_subsystem(tree, parts[0])
        if not sub:
            print(f"[add] Error: Subsystem '{parts[0]}' not found")
            return False
        new_node = {"name": name, "summary": summary, "capabilities": []}
        sub.setdefault("domains", []).append(new_node)
        print(f"[add] Added domain '{name}' to subsystem '{parts[0]}'")
        return True

    elif len(parts) == 2:
        # Add capability to domain
        sub = find_subsystem(tree, parts[0])
        if not sub:
            print(f"[add] Error: Subsystem '{parts[0]}' not found")
            return False
        dom = find_domain(sub, parts[1])
        if not dom:
            print(f"[add] Error: Domain '{parts[1]}' not found in '{parts[0]}'")
            return False
        new_node = {"name": name, "summary": summary}
        dom.setdefault("capabilities", []).append(new_node)
        print(f"[add] Added capability '{name}' to domain '{parts[0]}/{parts[1]}'")
        return True

    else:
        print("[add] Error: Cannot add deeper than capability level")
        return False


# ─── remove ───────────────────────────────────────────────────────────────────

def cmd_remove(tree: dict, path: str):
    """Remove a node at the given path."""
    parts = parse_path(path)

    if len(parts) == 1:
        sub = find_subsystem(tree, parts[0])
        if not sub:
            print(f"[remove] Error: Subsystem '{parts[0]}' not found")
            return False
        tree["system"]["subsystems"].remove(sub)
        print(f"[remove] Removed subsystem '{parts[0]}'")
        return True

    elif len(parts) == 2:
        sub = find_subsystem(tree, parts[0])
        if not sub:
            print(f"[remove] Error: Subsystem '{parts[0]}' not found")
            return False
        dom = find_domain(sub, parts[1])
        if not dom:
            print(f"[remove] Error: Domain '{parts[1]}' not found")
            return False
        sub["domains"].remove(dom)
        print(f"[remove] Removed domain '{parts[1]}' from '{parts[0]}'")
        return True

    elif len(parts) == 3:
        sub = find_subsystem(tree, parts[0])
        if not sub:
            print(f"[remove] Error: Subsystem '{parts[0]}' not found")
            return False
        dom = find_domain(sub, parts[1])
        if not dom:
            print(f"[remove] Error: Domain '{parts[1]}' not found")
            return False
        cap = find_capability(dom, parts[2])
        if not cap:
            print(f"[remove] Error: Capability '{parts[2]}' not found")
            return False
        dom["capabilities"].remove(cap)
        print(f"[remove] Removed capability '{parts[2]}'")
        return True

    else:
        print("[remove] Error: Invalid path")
        return False


# ─── CLI ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="System tree management tool for microservice division"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # show
    p_show = subparsers.add_parser("show", help="Display the current system tree")
    p_show.add_argument("output_dir", help="Directory containing system_tree.json")

    # validate
    p_val = subparsers.add_parser("validate", help="Validate tree structure")
    p_val.add_argument("output_dir", help="Directory containing system_tree.json")

    # move
    p_move = subparsers.add_parser("move", help="Move a domain or capability")
    p_move.add_argument("output_dir", help="Directory containing system_tree.json")
    p_move.add_argument("--source", required=True, help="Source path (e.g. 'Sub1/Domain1')")
    p_move.add_argument("--target", required=True, help="Target parent path (e.g. 'Sub2')")

    # merge
    p_merge = subparsers.add_parser("merge", help="Merge subsystems")
    p_merge.add_argument("output_dir", help="Directory containing system_tree.json")
    p_merge.add_argument("--sources", required=True, help="Comma-separated subsystem names to merge")
    p_merge.add_argument("--name", required=True, help="New subsystem name")
    p_merge.add_argument("--summary", default="", help="New subsystem description")

    # rename
    p_rename = subparsers.add_parser("rename", help="Rename a node")
    p_rename.add_argument("output_dir", help="Directory containing system_tree.json")
    p_rename.add_argument("--path", required=True, help="Path to the node")
    p_rename.add_argument("--new-name", required=True, help="New name")

    # add
    p_add = subparsers.add_parser("add", help="Add a new node")
    p_add.add_argument("output_dir", help="Directory containing system_tree.json")
    p_add.add_argument("--parent", default="", help="Parent path (empty=add subsystem)")
    p_add.add_argument("--name", required=True, help="New node name")
    p_add.add_argument("--summary", default="", help="Node description")

    # remove
    p_remove = subparsers.add_parser("remove", help="Remove a node")
    p_remove.add_argument("output_dir", help="Directory containing system_tree.json")
    p_remove.add_argument("--path", required=True, help="Path to the node to remove")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    tree = load_tree(args.output_dir)
    modified = False

    if args.command == "show":
        cmd_show(tree)
    elif args.command == "validate":
        cmd_validate(tree)
    elif args.command == "move":
        modified = cmd_move(tree, args.source, args.target)
    elif args.command == "merge":
        sources = [s.strip() for s in args.sources.split(",")]
        modified = cmd_merge(tree, sources, args.name, args.summary)
    elif args.command == "rename":
        modified = cmd_rename(tree, args.path, args.new_name)
    elif args.command == "add":
        modified = cmd_add(tree, args.parent, args.name, args.summary)
    elif args.command == "remove":
        modified = cmd_remove(tree, args.path)

    if modified:
        save_tree(args.output_dir, tree)
        print()
        cmd_show(tree)


if __name__ == "__main__":
    main()
