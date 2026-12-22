"""Checks what happens when the GPU runs out of memory. Needs torch and transformers, but no GPU or model."""
import unittest
from concurrent.futures import ThreadPoolExecutor
import queue
import threading

import torch

from hf_model import HFModel


def fake(limit, batch=8):
    m = HFModel.__new__(HFModel)
    m.batch, m.q, m.sizes = batch, queue.Queue(), []

    def run_once(bodies):
        m.sizes.append(len(bodies))
        if len(bodies) > limit:
            raise torch.OutOfMemoryError("full")
        return [f"reply {b}" for b in bodies]
    m._run_once = run_once
    return m


class OutOfMemory(unittest.TestCase):
    def test_splits_and_keeps_order(self):
        m = fake(limit=3)
        self.assertEqual(m._run(list(range(8))), [f"reply {i}" for i in range(8)])
        self.assertEqual(m.batch, 2)

    def test_each_thread_gets_its_own_reply(self):
        m = fake(limit=1)
        threading.Thread(target=m._loop, daemon=True).start()
        with ThreadPoolExecutor(20) as ex:
            self.assertEqual(list(ex.map(m._generate, range(20))), [f"reply {i}" for i in range(20)])

    def test_single_request_that_does_not_fit_is_reported(self):
        with self.assertRaises(torch.OutOfMemoryError):
            fake(limit=0)._run([1, 2])


if __name__ == "__main__":
    unittest.main()
