import re


from textnode import TextNode, TextType, BlockType


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.PLAIN:
            new_nodes.append(node)
            continue
        if delimiter not in node.text:
            new_nodes.append(node)
            continue
        split_nodes = node.text.split(delimiter)
        if len(split_nodes) % 2 == 0:
            raise Exception("Unmatched delimiter")
        for i, split in enumerate(split_nodes):
            if split == "":
                continue
            if i % 2 == 0:
                new_nodes.append(TextNode(split_nodes[i], node.text_type))
            else:
                new_nodes.append(TextNode(split_nodes[i], text_type))
    return new_nodes


def split_nodes_image(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.PLAIN:
            new_nodes.append(node)
            continue
        rest = node.text
        markdown_images = extract_markdown_images(rest)
        if len(markdown_images) == 0:
            new_nodes.append(node)
            continue
        for pair in markdown_images:
            split = rest.split(f"![{pair[0]}]({pair[1]})", 1)
            if len(split) == 2:
                if split[0] != "":
                    new_nodes.append(TextNode(split[0], node.text_type))
                new_nodes.append(TextNode(pair[0], TextType.IMAGE, pair[1]))
                rest = split[1]
        if rest != "":
            new_nodes.append(TextNode(rest, node.text_type))
    return new_nodes


def split_nodes_links(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.PLAIN:
            new_nodes.append(node)
            continue
        rest = node.text
        markdown_links = extract_markdown_links(rest)
        if len(markdown_links) == 0:
            new_nodes.append(node)
            continue
        for pair in markdown_links:
            split = rest.split(f"[{pair[0]}]({pair[1]})", 1)
            if len(split) == 2:
                if split[0] != "":
                    new_nodes.append(TextNode(split[0], node.text_type))
                new_nodes.append(TextNode(pair[0], TextType.LINK, pair[1]))
                rest = split[1]
        if rest != "":
            new_nodes.append(TextNode(rest, node.text_type))
    return new_nodes


def text_to_textnodes(text):
    res = []
    text_node = TextNode(text, "plain")
    res = split_nodes_delimiter([text_node], "**", "bold")
    res = split_nodes_delimiter(res, "_", "italic")
    res = split_nodes_delimiter(res, "`", "code")
    res = split_nodes_image(res)
    res = split_nodes_links(res)
    return res


def extract_markdown_images(text):
    images = []
    images += re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return images


def extract_markdown_links(text):
    links = []
    links += re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return links


def markdown_to_blocks(markdown):
    split = markdown.strip().split("\n\n")
    for i in range(0, len(split)):
        split[i].strip()
        if split[i] == "":
            split.remove(split[i])
    return split


def block_to_block_type(block):
    if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING
    elif block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    elif block.startswith(">"):
        return BlockType.QUOTE
    elif block.startswith("- "):
        return BlockType.ULIST
    elif block.startswith("1. "):
        return BlockType.OLIST
    else:
        return BlockType.PARAGRAPH
