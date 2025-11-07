from htmlnode import HTMLNode, LeafNode, ParentNode
from textnode import *
from formatters import *


def text_node_to_html_node(text_node):
    if text_node.text_type not in (TextType.PLAIN, TextType.BOLD, TextType.ITALIC, TextType.CODE, TextType.IMAGE, TextType.LINK):
        raise Exception("Unsupported text type")
    elif text_node.text_type == TextType.PLAIN:
        return LeafNode(None, text_node.text)
    elif text_node.text_type == TextType.BOLD:
        return LeafNode("b", text_node.text)
    elif text_node.text_type == TextType.ITALIC:
        return LeafNode("i", text_node.text)
    elif text_node.text_type == TextType.CODE:
        return LeafNode("code", text_node.text)
    elif text_node.text_type == TextType.LINK:
        return LeafNode("a", text_node.text, {"href": text_node.url})
    elif text_node.text_type == TextType.IMAGE:
        return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})


def markdown_to_blocks(markdown):
    split = markdown.split('\n\n')
    blocks = [block.strip() for block in split]
    return [block for block in blocks if block != '']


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


def text_to_children(text):
    children = []
    text_nodes = text_to_textnodes(text)
    for node in text_nodes:
        children.append(text_node_to_html_node(node))
    return children


def block_to_heading(block):
    heads = 0
    for i in range(len(block)):
        if block[i] != '#':
            break
        heads += 1
    if heads >= 1 and heads <= 6:
        text = block[heads:]
        if text.startswith(' '):
            text = text[1:]
        if text == '':
            raise Exception('No title found')
        tag = f'h{heads}'
        children = text_to_children(text)
        return ParentNode(tag, children)
    raise Exception('No title found')


def parse_unordered_list(block):
    block_list = [item for item in block.split('\n')]
    out = []
    for string in block_list:
        line = string.lstrip()
        if line.startswith('- '):
            out.append(line[2:].strip())
        elif line.startswith('-'):
            out.append(line[1:].strip())
    return out


def parse_ordered_list(block):
    block_list = [item for item in block.split('\n')]
    out = []
    for string in block_list:
        line = string.lstrip()
        i = 0
        while i < len(line) and line[i].isdigit():
            i += 1
        if i > 0 and i < len(line) and line[i] == '.':
            content = line[i + 1:]
            if content.startswith(' '):
                content = content[1:]
            if content != '':
                out.append(content.strip())
    return out


def strip_code_fence(block):
    text = block.strip(' ')
    lines = text.splitlines()
    if lines and lines[0].strip().startswith('```'):
        lines = lines[1:]
    if lines and lines[-1].strip().startswith('```'):
        lines = lines[:-1]
    if lines and lines[0] == '':
        lines = lines[1:]
    text = '\n'.join(lines)
    if not text.endswith('\n'):
        text += '\n'
    return text


def normalize_paragraph_text(block):
    strip = block.strip()
    text = ''
    for char in strip:
        if char != '\n':
            text += char
        else:
            text += ' '
    return text


def markdown_to_html(markdown):
    blocks = markdown_to_blocks(markdown)
    children = []
    for block in blocks:
        block_type = block_to_block_type(block)
        if block_type == BlockType.HEADING:
            children.append(block_to_heading(block))
        elif block_type == BlockType.QUOTE:
            lines = [ln.lstrip() for ln in block.splitlines()]
            stripped = []
            for ln in lines:
                if ln.startswith("> "):
                    stripped.append(ln[2:])
                elif ln.startswith(">"):
                    stripped.append(ln[1:])
                elif ln.strip() != "":
                    stripped.append(ln)
            text = " ".join(stripped).strip()
            children.append(ParentNode("blockquote", text_to_children(text)))
        elif block_type == BlockType.ULIST:
            items = parse_unordered_list(block)
            nodes = [ParentNode('li', text_to_children(item)) for item in items]
            children.append(ParentNode('ul', nodes))
        elif block_type == BlockType.OLIST:
            items = parse_ordered_list(block)
            nodes = [ParentNode('li', text_to_children(item)) for item in items]
            children.append(ParentNode('ol', nodes))
        elif block_type == BlockType.CODE:
            code = strip_code_fence(block)
            leaf = LeafNode('code', code)
            pre_parent = ParentNode('pre', [leaf])
            children.append(pre_parent)
        elif block_type == BlockType.PARAGRAPH:
            text = normalize_paragraph_text(block)
            if text != '':
                children.append(ParentNode('p', text_to_children(text)))
    return ParentNode('div', children)
