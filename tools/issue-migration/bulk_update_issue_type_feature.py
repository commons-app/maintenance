import requests
import time

GITHUB_TOKEN = "Place github token here"   
REPO_OWNER = "commons-app"
REPO_NAME = "apps-android-commons"
DRY_RUN = False     #  set to True to simulate only (no changes will be made)

headers = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

# gets ID of the issue type "Feature"
def get_issue_type_id():
    query = """
    query($owner:String!, $repo:String!) {
      repository(owner:$owner, name:$repo) {
        issueTypes(first:20) {
          nodes {
            id
            name
          }
        }
      }
    }
    """
    variables = {"owner": REPO_OWNER, "repo": REPO_NAME}
    r = requests.post("https://api.github.com/graphql", json={"query": query, "variables": variables}, headers=headers)
    data = r.json()
    for t in data["data"]["repository"]["issueTypes"]["nodes"]:
        if t["name"].lower() == "feature":
            return t["id"]
    raise Exception(" Could not find Issue Type: Feature")

# fetches the list of open issues with label "enhancement"
def get_issues_with_enhancement():
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/issues?state=open&labels=enhancement&per_page=100"
    issues = []
    while True:
        r = requests.get(url, headers=headers)
        data = r.json()
        issues.extend(data)
        if "next" in r.links:
            url = r.links["next"]["url"]
        else:
            break
    return issues

#  updates the issue type to "Feature"
def update_issue_type(issue_node_id, type_id, issue_number):
    mutation = """
    mutation($issueId:ID!, $typeId:ID!) {
      updateIssue(input:{id:$issueId, issueTypeId:$typeId}) {
        issue {
          number
        }
      }
    }
    """
    variables = {"issueId": issue_node_id, "typeId": type_id}

    if DRY_RUN:
        print(f"[DRY RUN] Would set Type=Feature for issue #{issue_number}")
        return

    r = requests.post("https://api.github.com/graphql", json={"query": mutation, "variables": variables}, headers=headers)
    if r.status_code == 200:
        print(f" Updated Type for issue #{issue_number}")
    else:
        print(f" Failed Type update on #{issue_number} → {r.text}")

#  removees the "enhancement" label from the issue
def remove_label(issue_number):
    if DRY_RUN:
        print(f"[DRY RUN] Would remove enhancement label from #{issue_number}")
        return

    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/issues/{issue_number}/labels/enhancement"
    r = requests.delete(url, headers=headers)
    if r.status_code in [200, 204]:
        print(f"  Removed label from issue #{issue_number}")
    else:
        print(f"  Could not remove label from #{issue_number}: {r.text}")

#  the main script logic
if __name__ == "__main__":
    print("\n Fetching issue type ID for 'Feature'...")
    feature_type_id = get_issue_type_id()
    print(f" Feature type ID: {feature_type_id}\n")

    print(" Fetching issues labeled 'enhancement'...")
    issues = get_issues_with_enhancement()
    print(f" Found {len(issues)} open issues with label 'enhancement'\n")

    for issue in issues:
        number = issue["number"]
        node_id = issue["node_id"]

        remove_label(number)
        update_issue_type(node_id, feature_type_id, number)
        time.sleep(0.2)   # to avoid hitting rate limits 

    print("\n DONE! (Full batch processed)")
