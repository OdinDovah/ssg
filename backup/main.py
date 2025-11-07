from textnode import TextNode
import os
import shutil


def rm_copy(src, dest):
    shutil.rmtree(dest)
    for file in src:
        shutil.copytree(file, dest)


def main():
    rm_copy('/home/cody/src/odin/ssg/src/', '/home/cody/src/odin/ssg/public/')


if __name__ == '__main__':
    main()
