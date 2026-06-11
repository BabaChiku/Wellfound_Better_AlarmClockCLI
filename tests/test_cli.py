import unittest
import sys
from unittest.mock import patch
from io import StringIO

from alarm.cli_parser import CLIParser

class TestCLIParser(unittest.TestCase):

    @patch('sys.argv', ['main.py', '--time', '14:30'])
    def test_valid_time_string_parses_correctly(self) -> None:
        """
        Given a valid time string in sys.argv
        When parsed
        Then it should return the time and default message
        """
        parser = CLIParser()
        time_str, message, timezone_str = parser.parse_and_validate()
        
        self.assertEqual(time_str, "14:30")
        self.assertEqual(message, "Alarm completed!")
        self.assertIsNone(timezone_str)

    @patch('sys.argv', ['main.py', '--time', '09:05', '--message', 'Wake Up!', '--timezone', 'UTC'])
    def test_all_arguments_parse_correctly(self) -> None:
        """
        Given all valid arguments in sys.argv
        When parsed
        Then it should return all expected values
        """
        parser = CLIParser()
        time_str, message, timezone_str = parser.parse_and_validate()
        
        self.assertEqual(time_str, "09:05")
        self.assertEqual(message, "Wake Up!")
        self.assertEqual(timezone_str, "UTC")

    @patch('sys.argv', ['main.py', '--time', '25:99'])
    @patch('sys.stderr', new_callable=StringIO)
    def test_invalid_time_string_exits_gracefully(self, mock_stderr: StringIO) -> None:
        """
        Given an invalid time string (e.g., 25:99)
        When parsed
        Then it should print a human-readable error to stderr and exit with code 1
        """
        parser = CLIParser()
        
        with self.assertRaises(SystemExit) as cm:
            parser.parse_and_validate()
            
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("Invalid time format", mock_stderr.getvalue())

if __name__ == '__main__':
    unittest.main()
