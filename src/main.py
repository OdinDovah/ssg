from os.path import exists
import sys
from converters import markdown_to_html
from textnode import TextNode
import os
import shutil


def rm_copy(src, dest):
    if os.path.exists(dest):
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


def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, encoding="utf-8") as md:
        markdown = md.read()
        content = markdown_to_html(markdown).to_html()
        title = extract_title(markdown)
    with open(template_path, encoding="utf-8") as tmplt:
        template = tmplt.read()
        template = template.replace('{{ Title }}', title).replace('{{ Content }}', content).replace('href="/', f'href="{basepath}').replace('src="/', f'src="{basepath}')
    if not os.path.exists(os.path.dirname(dest_path)):
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, 'w', encoding="utf-8") as file:
        file.write(template)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    dir_content = os.listdir(dir_path_content)
    for name in dir_content:
        path = os.path.join(dir_path_content, name)
        if os.path.isfile(path) and name.endswith('.md'):

            with open(path, encoding="utf-8") as md:
                markdown = md.read()
            content = markdown_to_html(markdown).to_html()
            title = extract_title(markdown)

            with open(template_path, encoding="utf-8") as tmplt:
                template = tmplt.read()
                template = template.replace('{{ Title }}', title).replace('{{ Content }}', content).replace('href="/', f'href="{basepath}').replace('src="/', f'src="{basepath}')

            out_name = name[:-3] + '.html'
            os.makedirs(dest_dir_path, exist_ok=True)
            out_path = os.path.join(dest_dir_path, out_name)

            with open(out_path, 'w', encoding="utf-8") as file:
                file.write(template)

        elif os.path.isdir(path):
            dest_path = os.path.join(dest_dir_path, name)
            os.makedirs(dest_path, exist_ok=True)
            generate_pages_recursive(path, template_path, dest_path, basepath)


def main():
    if len(sys.argv) > 1:
        basepath = sys.argv[1]
    else:
        basepath = '/'
    rm_copy('static/', 'docs/')
    generate_pages_recursive('content/', 'template.html', 'docs/', basepath)


if __name__ == '__main__':
    main()
