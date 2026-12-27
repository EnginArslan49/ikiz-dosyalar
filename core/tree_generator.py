def buildTree(items, translate):
    tree = {}
    for item in items:
        *folders, name = item.relativePath.split("/")
        node = tree
        for folder in folders:
            node = node.setdefault((folder, True), {})
        node[(name, False)] = item.status

    lines = []

    def walk(node, indent):
        ordered = sorted(node, key=lambda key: (key[1], key[0].casefold()))
        for position, key in enumerate(ordered):
            name, isFolder = key
            last = position == len(ordered) - 1
            branch = "└── " if last else "├── "
            label = f"{name}/" if isFolder else f"{name} [{translate(node[key].value)}]"
            lines.append(indent + branch + label)
            if isFolder:
                walk(node[key], indent + ("    " if last else "│   "))

    walk(tree, "")
    return lines
