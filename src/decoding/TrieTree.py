from llm_sdk import Small_LLM_Model
from typing import List

class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False

class TokenTrie:
    def __init__(self):
        self.root = TrieNode() 

    def insert(self, tokens: List[int]):
        node = self.root

        for token in tokens:
            if token not in node.children:
                node.children[token] = TrieNode()
            node = node.children[token]
        node.is_end_of_word = True
        return
    
    def search(self, tokens: List[int]) -> bool:
        node = self.root
        for token in tokens:
            if token not in node.children:
                return False
            node = node.children[token]
        return node.is_end_of_word

    def starts_with(self, tokens: List[int]) -> bool:
        node = self.root
        for token in tokens:
            if token not in node.children:
                return False
            node = node.children[token]
        return True
