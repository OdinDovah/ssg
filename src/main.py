from os.path import exists
from converters import markdown_to_html
from textnode import TextNode
import os
import shutil


def rm_copy(src, dest):
    shutil.rmtree(dest)
    if os.path.exists(src):
        if os.path.isdir(src):
            shutil.copytree(src, dest)
        else:
            shutil.copy(src, dest)
    else:
        print(f'{src} not found')


def extract_title(markdown):
    for line in markdown.splitlines():
        if line.lstrip().startswith('# '):
            return line.lstrip()[2:].strip()
    raise Exception('No h1 title found')


def generate_page(from_path, template_path, dest_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, encoding="utf-8") as md:
        markdown = md.read()
        content = markdown_to_html(markdown).to_html()
        title = extract_title(markdown)
    with open(template_path, encoding="utf-8") as tmplt:
        template = tmplt.read()
        template = template.replace('{{ Title }}', title)
        template = template.replace('{{ Content }}', content)
    if not os.path.exists(os.path.dirname(dest_path)):
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, 'w', encoding="utf-8") as file:
        file.write(template)


def main():
    rm_copy('static/', 'public/')
    generate_page('content/index.md', 'template.html', 'public/index.html')


if __name__ == '__main__':
    main()
