import requests
import json
import os

class EndeeClient:
    def __init__(self, base_url="http://localhost:8080", auth_token=None):
        self.base_url = base_url
        self.headers = {"Content-Type": "application/json"}
        if auth_token:
            self.headers["Authorization"] = auth_token

    def is_alive(self):
        try:
            resp = requests.get(f"{self.base_url}/api/v1/health", headers=self.headers)
            return resp.status_code == 200
        except requests.exceptions.ConnectionError:
            return False

    def create_index(self, index_name, dim=384, space_type="l2", quant_level="float32"):
        url = f"{self.base_url}/api/v1/index/create"
        payload = {
            "index_name": index_name,
            "dim": dim,
            "space_type": space_type,
            "precision": quant_level,
            "M": 16,
            "ef_con": 200
        }
        resp = requests.post(url, json=payload, headers=self.headers)
        if resp.status_code not in [200, 201, 409]: # 409 means already exists usually
            raise Exception(f"Failed to create index: {resp.text}")
        return resp.json()

    def insert_vectors(self, index_name, vectors):
        """
        vectors: list of dicts with 'id', 'vector', 'sparse_indices', 'sparse_values'
        Example:
        [
            {"id": "doc1", "vector": [0.1, ...], "sparse_indices": [], "sparse_values": []}
        ]
        """
        url = f"{self.base_url}/api/v1/index/{index_name}/vector/insert"
        # The API expects JSON or MsgPack. Using JSON for simplicity.
        resp = requests.post(url, json=vectors, headers=self.headers)
        if resp.status_code != 200:
            raise Exception(f"Failed to insert vectors: {resp.text}")
        return True

    def search(self, index_name, query_vector, k=5):
        url = f"{self.base_url}/api/v1/index/{index_name}/search"
        payload = {
            "vector": query_vector,
            "k": k,
            "include_vectors": False
        }
        
        resp = requests.post(url, json=payload, headers=self.headers)
        
        if resp.status_code != 200:
            raise Exception(f"Search failed: {resp.text}")
        
        try:
             import msgpack
             data = msgpack.unpackb(resp.content, raw=False)
             return data
        except Exception as e:
             return resp.json()

