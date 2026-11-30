# --------------------------------------------------------------------------------------------
#  Copyright (c) 2024 Bentley Systems, Incorporated. All rights reserved.
# --------------------------------------------------------------------------------------------

import abc
import collections.abc
import unittest
from unittest.mock import patch

import pure_interface
import pure_interface.errors
import pure_interface.interface as interface_module


class TestNoContentChecks(unittest.TestCase):
    def test_simple_empty_functions_do_not_use_extended_check(self):
        def empty_with_pass():
            pass

        def empty_with_docstring():
            """A comment."""

        def empty_with_docstring_and_pass():
            """A comment."""
            pass

        with patch.object(interface_module, "_is_not_implemented_function") as extended_check:
            for func in (empty_with_pass, empty_with_docstring, empty_with_docstring_and_pass):
                with self.subTest(func=func.__name__):
                    self.assertTrue(interface_module._is_empty_function(func))

            extended_check.assert_not_called()

    def test_empty_function_passes(self):
        class IAnimal(pure_interface.Interface):
            def speak(self, volume):
                pass

            def move(self, to):
                """a comment"""
                pass

            def sleep(self, duration):
                "a comment"

            @property
            @abc.abstractmethod
            def weight(self):
                pass

            @property
            def height(self):
                """A comment"""
                return None

            @height.setter
            def height(self, height):
                pass

    def test_raise_function_passes(self):
        class IAnimal(pure_interface.Interface):
            def speak(self, volume):
                raise NotImplementedError()

            def move(self, to):
                """a comment"""
                raise NotImplementedError("subclass must provide")

            def sleep(self, duration):
                """a comment"""
                msg = "msg {}".format(self.__class__.__name__)
                raise NotImplementedError(msg)

    def test_async_function_passes(self):
        class IAnimal(pure_interface.Interface):
            async def speak(self, volume):
                pass

            async def move(self, to):
                """a comment"""
                raise NotImplementedError("subclass must provide")

            async def sleep(self, duration):
                """a comment"""
                pass

    def test_raise_other_fails(self):
        with self.assertRaises(pure_interface.InterfaceError):

            class INotAnimal(pure_interface.Interface):
                def bad_method(self):
                    """a comment"""
                    msg = "msg {}".format(self.__class__.__name__)
                    raise RuntimeError(msg)

    def test_function_with_body_fails(self):
        with self.assertRaises(pure_interface.errors.InterfaceError):

            class IAnimal(pure_interface.Interface):
                def speak(self, volume):
                    if volume > 0:
                        print("hello" + "!" * int(volume))

    def test_abstract_function_with_body_fails(self):
        with self.assertRaises(pure_interface.errors.InterfaceError):

            class IAnimal(pure_interface.Interface):
                @abc.abstractmethod
                def speak(self, volume):
                    if volume > 0:
                        print("hello" + "!" * int(volume))

    def test_abstract_classmethod_with_body_fails(self):
        with self.assertRaises(pure_interface.errors.InterfaceError):

            class IAnimal(pure_interface.Interface):
                @classmethod
                @abc.abstractmethod
                def speak(cls, volume):
                    if volume > 0:
                        print("hello" + "!" * int(volume))

    def test_property_with_body_fails(self):
        with self.assertRaises(pure_interface.errors.InterfaceError):

            class IAnimal(pure_interface.Interface):
                @property
                def height(self):
                    return self

    def test_std_lib_abc_passes(self):

        class ITest(collections.abc.Sized, pure_interface.Interface):
            pass
