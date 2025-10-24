import yaml
import os

SPEC_FILE = 'petstore.yaml'
OUTPUT_DIR = 'docs'

def generate_endpoint_markdown(path, method, details):
    """Generates a Markdown string for a single endpoint."""
    summary = details.get('summary', 'No summary provided.')
    description = details.get('description', 'No description provided.')

    # Create a clean filename from the path and method
    filename = os.path.join(OUTPUT_DIR, f"{path.strip('/').replace('/', '_')}_{method.lower()}.md")

    md_content = f"## `{method.upper()} {path}`\n\n"
    md_content += f"**Summary:** {summary}\n\n"
    md_content += f"**Description:** {description}\n\n"
    
    # --- Parameters Table ---
    parameters = details.get('parameters')
    if parameters:
        md_content += "### Request Parameters\n"
        md_content += "| Name | In | Type | Required | Description |\n"
        md_content += "|---|---|---|---|---|\n"
        for param in parameters:
            name = param.get('name', '')
            location = param.get('in', '')
            schema = param.get('schema', {})
            param_type = schema.get('type', 'string')
            required = 'Yes' if param.get('required') else 'No'
            param_desc = param.get('description', '')
            
            md_content += f"| `{name}` | {location} | {param_type} | {required} | {param_desc} |\n"
        md_content += "\n"

    # --- Basic Responses ---
    responses = details.get('responses')
    if responses:
        md_content += "### Responses\n"
        for code, response_details in responses.items():
            desc = response_details.get('description', 'Successful operation.')
            md_content += f"* **{code}:** {desc}\n"

    with open(filename, 'w') as f:
        f.write(md_content)
    
    return os.path.basename(filename)


def generate_documentation():
    """Main function to parse the spec and generate all docs."""
    print("Starting documentation generation...")
    
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    try:
        with open(SPEC_FILE, 'r') as f:
            spec = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: {SPEC_FILE} not found.")
        return
    except Exception as e:
        print(f"Error parsing YAML: {e}")
        return

    # Extract info for a main index page
    title = spec.get('info', {}).get('title', 'API Reference')
    version = spec.get('info', {}).get('version', '1.0.0')
    description = spec.get('info', {}).get('description', 'Automated API Documentation.')

    index_content = f"# {title} (v{version})\n\n{description}\n\n"
    index_content += "## Available Endpoints\n"

    # Iterate through paths and generate files
    paths = spec.get('paths', {})
    generated_files = []
    
    for path, methods in paths.items():
        for method, details in methods.items():
            if method.lower() in ['get', 'post', 'put', 'delete']:
                filename = generate_endpoint_markdown(path, method, details)
                generated_files.append(filename)
                
                # Add link to the index page
                link_title = details.get('summary', f'{method.upper()} {path}')
                index_content += f"* [{link_title}](#{path.strip('/').replace('/', '_')}_{method.lower()})\n"
                
    # Write the main index file
    with open(os.path.join(OUTPUT_DIR, 'README.md'), 'w') as f:
        f.write(index_content)
        generated_files.append('README.md')

    print(f"Documentation generation complete. Generated {len(paths)} endpoints into {len(generated_files)} files in the '{OUTPUT_DIR}' directory.")


if __name__ == '__main__':
    generate_documentation()