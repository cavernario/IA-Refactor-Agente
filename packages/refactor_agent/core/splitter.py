# packages/refactor_agent/core/normalize.py
import re
from copy import deepcopy

def to_list(x):
    return x if isinstance(x, list) else [x]

def insert_tags(task, default_tags=('refactor','auto')):
    if 'tags' not in task:
        task['tags'] = list(default_tags)
    return task

def add_no_log(task, fields=('passphrase','recipient')):
    if any(k in str(task) for k in fields):
        task['no_log'] = True
    return task

def add_creates(task, path_expr):
    task.setdefault('args', {})
    if 'creates' not in task['args']:
        task['args']['creates'] = path_expr
    return task

def replace_shell_patterns(task):
    """Heurísticas: s3 cp → amazon.aws.s3_object ; scp/ssh → synchronize/command+delegate ; rm → file absent."""
    if 'shell' in task:
        line = str(task['shell'])
        # aws s3 cp -> s3_object get
        m = re.search(r'aws\s+s3\s+cp\s+(.+?)\s+(.+)$', line)
        if m:
            src, dst = m.group(1), m.group(2)
            bucket_key = re.match(r's3://([^/]+)/(.+)', src)
            if bucket_key:
                bucket, obj = bucket_key.group(1), bucket_key.group(2)
                new = {
                    'amazon.aws.s3_object': {
                        'mode': 'get',
                        'region': "{{ aws_region }}",
                        'bucket': bucket,
                        'object': obj,
                        'dest': dst
                    }
                }
                task.pop('shell', None)
                task.update(new)
                task = add_creates(task, dst)
        # rm file -> file: state=absent
        if re.search(r'\brm\s+', line):
            m2 = re.search(r'rm\s+([^\s]+)', line)
            if m2:
                task.pop('shell', None)
                task.update({'file': {'path': m2.group(1), 'state': 'absent'}})
        # scp -> synchronize (push)
        if line.strip().startswith('scp'):
            # simplificado: el agente avanzado puede parsear user@host:dest
            task.pop('shell', None)
            task.update({
                'ansible.posix.synchronize': {
                    'src': "{{ path_base }}/{{ file_name_zip }}",
                    'dest': "{{ server_nfs_path_up }}/",
                    'mode': 'push',
                    'rsync_opts': ['--rsync-path=sudo rsync']
                },
                'delegate_to': "{{ server_nfs_ip }}",
                'become': True
            })
    return task

def collapse_ce_tc(tasks, vars_dict):
    """
    Detecta bloques duplicados CE/TC (mismo flujo con distinto sufijo) y los convierte en un loop.
    """
    new_tasks = []
    variants = [
        {'suffix': 'CE_CL', 'zip_var': 'file_name_zip'},
        {'suffix': 'CE_TC', 'zip_var': 'file_name_zip_tc'},
    ]

    loop_block = []
    capture = False
    for t in tasks:
        name = t.get('name','').lower()
        if any(x in name for x in ['download s3 file','verify file','up file on nfs','desencriptar','check status','remove gpg']):
            capture = True
            loop_block.append(t)
        elif capture and name.startswith('select last file'):
            # fin de bloque anterior, guardamos y reiniciamos
            capture = False
            if loop_block:
                new_tasks.append({'name':'process variants','vars':{'variants':variants},
                                  'loop':'{{ variants }}','loop_control':{'loop_var':'item'},
                                  'block': transform_block_for_loop(loop_block)})
                loop_block = []
            new_tasks.append(t)  # empieza bloque TC
        else:
            if capture:
                loop_block.append(t)
            else:
                new_tasks.append(t)

    if loop_block:
        new_tasks.append({'name':'process variants','vars':{'variants':variants},
                          'loop':'{{ variants }}','loop_control':{'loop_var':'item'},
                          'block': transform_block_for_loop(loop_block)})

    return new_tasks, vars_dict

def transform_block_for_loop(block):
    """Sustituye referencias file_name_zip/_tc por item.zip_var y aplica mejoras."""
    out = []
    for t in block:
        tt = deepcopy(t)
        s = str(tt)
        s = s.replace('{{file_name_zip_tc}}','{{ item.zip_var }}')
        s = s.replace('{{file_name_zip}}','{{ item.zip_var }}')
        # aquí podrías convertir basename/sed por regex Jinja si aparece
        out.append(tt)
    return out

def normalize_tasks(tasks, vars_dict):
    tasks_norm = []
    for task in to_list(tasks):
        t = deepcopy(task)
        t = replace_shell_patterns(t)
        t = insert_tags(t)
        t = add_no_log(t)
        tasks_norm.append(t)
    # compactar CE/TC a un loop
    tasks_norm, vars_norm = collapse_ce_tc(tasks_norm, vars_dict)
    return tasks_norm, vars_norm
