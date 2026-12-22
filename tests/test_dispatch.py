import sqlite3
import unittest
from contextlib import closing
from ai00 import stores, dispatch
from ai00.security import Principal

class DispatchTests(unittest.TestCase):
    def test_stop(self):
        with closing(sqlite3.connect(":memory:")) as db:
            stores.initialize(db)
            a=stores.bulk_create(db,"demo",1)[0][0]
            stores.set_active(db,True)
            dispatch.initialize(db)
            p=Principal(frozenset([a]))
            with self.assertRaises(PermissionError):
                dispatch.run_mock(db,p,a,lambda s:s)
            dispatch.set_stopped(db,False)
            with self.assertRaises(PermissionError):
                dispatch.run_mock(db,p,a,lambda s:self.fail('legacy callback'))
            dispatch.set_stopped(db,True)
            with self.assertRaises(PermissionError):
                dispatch.run_mock(db,p,a,lambda s:s)
