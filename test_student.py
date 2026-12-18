"""Run exactly the same numerical checks on your editable implementation."""
if __name__ == "__main__":
    import unittest
    import starter
    import test_project
    test_project.lab = starter
    unittest.main(module=test_project, verbosity=2)
