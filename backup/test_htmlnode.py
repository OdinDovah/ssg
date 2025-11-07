import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode

test_props = {
    "href": "https://www.google.com"
}

class TestHTMLNode(unittest.TestCase):
    def test_prop_not_none(self):
        node = HTMLNode("Boot.dev", "https://www.boot.dev", None, test_props)
        self.assertIsNotNone(node.props)

    def test_props_none(self):
        node = HTMLNode("Boot.dev", "https://www.boot.dev")
        self.assertIsNone(node.props)

    def test_props_not_dict(self):
        node = HTMLNode("Boot.dev", "https://www.boot.dev", None, "Not a prop")
        self.assertNotIsInstance(node.props, dict)

    def test_props_is_dict(self):
        node = HTMLNode("Boot.dev", "https://www.boot.dev", None, test_props)
        self.assertIsInstance(node.props, dict)


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a(self):
        node = LeafNode("a", "Link", test_props)
        self.assertEqual(node.to_html(), '<a href="https://www.google.com">Link</a>')

    def test_leaf_to_html_b(self):
        node = LeafNode("b", "Bold Text")
        self.assertEqual(node.to_html(), "<b>Bold Text</b>")


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_empty_list(self):
        child_node = ParentNode("span", [])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span></span></div>",
        )

    def test_to_html_no_tag(self):
        child_node = LeafNode(None, "Plain text")
        node = ParentNode(None, [child_node])
        self.assertRaises(ValueError, node.to_html)

    def test_to_html_no_child(self):
        node = ParentNode("div", None)
        self.assertRaises(ValueError, node.to_html)


if __name__ == "__main__":
    unittest.main()
