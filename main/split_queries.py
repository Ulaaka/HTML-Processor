import ast, os, sys
if len(sys.argv) != 2: sys.exit('usage: python split_visual.py path/to/visual.py')
src = open(sys.argv[1], encoding='utf-8').read(); lines = src.split('\n')
tree = ast.parse(src)

GROUPS = {
    'theme': 'TABLE_STYLE COLORS TIMELINE_CENTRE NETWORKS_STYLE MONTHS DARK CHART_COLORS CHART_FONT NEUTRAL_LINE CHART_THEME SEQUENTIAL polish_graph',
    'inputs': 'create_button create_date_range create_slider create_dropdown create_single_day create_number_input create_filter_details create_filter_panel create_number_range create_password_input create_text_input create_pin_input create_upload_button create_checkbox',
    'components': 'create_block create_accordion create_scroll_area create_card create_row_3 create_timeline_videos create_timeline_channel create_timeline_format create_table filter_data create_stats_card create_details_row create_time_interval create_text_link create_paper create_load_screen create_countdown create_error_text',
    'basic_charts': 'create_horizontal_bar_graph create_grouped_bar_graph create_line_graph create_stacked_bar_graph create_pareto_graph create_pie_graph create_dot_graph scatter_graph create_scatter_length_distribution_graph',
    'advanced_charts': 'create_bump_graph create_tree_map_graph create_clock_graph create_streaks_graph create_calendar_heatmap_graph create_cluster_graph',
}
where = {n: f for f, names in GROUPS.items() for n in names.split()}

def defined(node):
    if isinstance(node, ast.FunctionDef): return [node.name]
    return [n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]

imports, parts, seen = [], {f: [] for f in GROUPS}, []
for node in tree.body:
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        imports.append(node); continue
    names = defined(node)
    unknown = [n for n in names if n not in where]
    if not names or unknown: sys.exit(f'line {node.lineno}: not assigned to a file: {unknown}')
    start = min([node.lineno] + [d.lineno for d in getattr(node, 'decorator_list', [])])
    parts[where[names[0]]].append((node, '\n'.join(lines[start - 1:node.end_lineno])))
    seen += names

out = 'split_visual'; os.makedirs(out)
def write(name, text):
    with open(f'{out}/{name}.py', 'w', encoding='utf-8') as fh: fh.write(text.rstrip() + '\n')

for f, items in parts.items():
    used = {n.id for node, _ in items for n in ast.walk(node) if isinstance(n, ast.Name)}
    head = []
    for imp in imports:
        keep = [a for a in imp.names if (a.asname or a.name.split('.')[0]) in used]
        if keep:
            new = ast.Import(names=keep) if isinstance(imp, ast.Import) else ast.ImportFrom(module=imp.module, names=keep, level=imp.level)
            head.append(ast.unparse(new))
    for other in GROUPS:
        need = sorted(n for n in used if where.get(n) == other and other != f)
        if need: head.append(f"from .{other} import {', '.join(need)}")
    body = '\n\n\n'.join(text for _, text in items)
    write(f, '\n'.join(head) + '\n\n\n' + body)

write('__init__', '\n'.join(f"from .{f} import {', '.join(n for n in GROUPS[f].split() if n in seen)}" for f in GROUPS))

total = 0
for f, items in parts.items():
    text = open(f'{out}/{f}.py', encoding='utf-8').read()
    got = [ast.dump(n) for n in ast.parse(text).body if not isinstance(n, (ast.Import, ast.ImportFrom))]
    assert got == [ast.dump(n) for n, _ in items], f'{f}.py differs from the original'
    total += len(items)
    print(f'{f}.py', len(text.splitlines()), 'lines')
print('verified blocks:', total)