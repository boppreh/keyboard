"""Regression tests for the Windows low-level keyboard hook. No real hook is installed."""
import gc
import sys
import unittest
import weakref


@unittest.skipUnless(sys.platform == "win32", "Windows backend")
class WindowsHookCleanup(unittest.TestCase):
    def exercise(self, handle):
        from unittest.mock import patch
        from keyboard import _winkeyboard as backend

        callbacks = []
        exits = []
        removed = []

        def install(kind, callback, module, thread):
            callbacks.append(weakref.ref(callback))
            return handle

        def remove(value):
            self.assertIsNotNone(callbacks[0]())
            removed.append(value)
            return True

        def register(func, *args):
            exits.append((func, args))

        with patch.object(backend, "_setup_name_tables", lambda: None), \
                patch.object(backend, "SetWindowsHookEx", install), \
                patch.object(backend, "UnhookWindowsHookEx", remove), \
                patch.object(backend.atexit, "register", register):
            backend.prepare_intercept(lambda event: True)
            gc.collect()
            self.assertEqual(len(callbacks), 1)
            if handle:
                self.assertIsNotNone(callbacks[0]())
            for func, args in reversed(exits):
                func(*args)
        return removed

    def test_unhook_uses_returned_handle_and_keeps_callback_alive(self):
        self.assertEqual(self.exercise(12345), [12345])

    def test_no_unhook_for_null_handle(self):
        self.assertEqual(self.exercise(None), [])
