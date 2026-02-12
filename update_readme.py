import re
import sys

def update_readme_with_contributors(contributors_table_path, readme_path):
    """
    Update the README file with the new contributors table.
    
    Args:
        contributors_table_path: Path to the file containing the new contributors table
        readme_path: Path to the README file to update
    
    Returns:
        bool: True if the README was updated, False otherwise
    """
    # Read the contributors table
    try:
        with open(contributors_table_path, 'r') as f:
            new_table = f.read().strip()
    except FileNotFoundError:
        print(f"Error: Contributors table file not found: {contributors_table_path}", file=sys.stderr)
        sys.exit(1)
    
    # Read the README
    try:
        with open(readme_path, 'r') as f:
            readme_content = f.read()
    except FileNotFoundError:
        print(f"Error: README file not found: {readme_path}", file=sys.stderr)
        sys.exit(1)
    
    # Find the Contributors section and replace it
    # Pattern: Find everything between "## Contributors ##" and ".. and [many more]"
    pattern = r'(## Contributors ##\s+Thank you all for your work!\s+)(.*?)(\s+\.\. and \[many more\])'
    
    # Check if the pattern matches
    if not re.search(pattern, readme_content, flags=re.DOTALL):
        print("Error: Could not find Contributors section in README. The README format may have changed.", file=sys.stderr)
        print("Expected to find: '## Contributors ##' followed by 'Thank you all for your work!' and '.. and [many more]'", file=sys.stderr)
        sys.exit(1)
    
    replacement = r'\1' + new_table + r'\3'
    updated_content = re.sub(pattern, replacement, readme_content, flags=re.DOTALL)
    
    # Verify the replacement was successful
    if updated_content == readme_content:
        print("Warning: No changes were made to the README. The contributors table may be identical.", file=sys.stderr)
        return False
    
    # Write the updated README
    try:
        with open(readme_path, 'w') as f:
            f.write(updated_content)
    except Exception as e:
        print(f"Error: Failed to write updated README: {e}", file=sys.stderr)
        sys.exit(1)
    
    print("README updated successfully")
    return True

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <contributors_table_file> <readme_file>", file=sys.stderr)
        sys.exit(1)
    
    contributors_table_path = sys.argv[1]
    readme_path = sys.argv[2]
    
    update_readme_with_contributors(contributors_table_path, readme_path)
