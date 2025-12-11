#!/usr/bin/python

# Copyright: (c) 2018, Terry Jones <terry.jones@example.org>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_own_module

short_description: Create or update a text file with given content.

version_added: "1.0.0"

description:
  - This module creates (or updates) a text file on the remote host.
  - The file path is specified by C(path).
  - The file content is specified by C(content).
  - The module is idempotent: it reports C(changed) only if file content differs.

options:
    path:
        description: file path on remote host
        required: true
        type: str
    content:
        description: file content
        required: true
        type: bool

author:
    - Mikhail Eremkin (@sergei4)
'''

EXAMPLES = r'''
- name: Create Hello World file
  my_own_module:
    path: /tmp/demo.txt
    content: Hello World!!!
'''

RETURN = r'''
path:
  description: Path to the file that has been managed.
  type: str
  returned: always
  sample: "/tmp/demo.txt"
changed:
  description: Whether the file was created or its content changed.
  type: bool
  returned: always
content:
  description: The content that should be stored in the file.
  type: str
  returned: always
'''

import os
from ansible.module_utils.basic import AnsibleModule


def run_module():
    module_args = dict(
        path=dict(type='str', required=True),
        content=dict(type='str', required=True),
    )

    result = dict(
        changed=False,
        path='',
        content='',
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    dest_path = module.params['path']
    desired_content = module.params['content']

    result['path'] = dest_path
    result['content'] = desired_content

    current_content = None
    if os.path.exists(dest_path):
        try:
            with open(dest_path, 'r', encoding='utf-8') as f:
                current_content = f.read()
        except Exception as e:
            module.fail_json(msg="Failed to read existing file: %s" % e, **result)

    if current_content != desired_content:
        result['changed'] = True

        if not module.check_mode:
            try:
                parent_dir = os.path.dirname(dest_path)
                if parent_dir and not os.path.exists(parent_dir):
                    os.makedirs(parent_dir, exist_ok=True)

                with open(dest_path, 'w', encoding='utf-8') as f:
                    f.write(desired_content)
            except Exception as e:
                module.fail_json(msg="Failed to write file: %s" % e, **result)
    else:
        result['changed'] = False

    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()