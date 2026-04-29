import math

# ========== DATA DEFINITIONS ==========

entities = {
    '食物类型': {
        'pos': (700, 500),
        'attrs': ['食物类型id', '显示顺序', '创建时间', '分类名称'],
        'pk': '食物类型id',
    },
    '食物单位': {
        'pos': (2100, 500),
        'attrs': ['食物单位id', '单位值', '创建时间', '单位名称', '食物'],
        'pk': '食物单位id',
    },
    '饮食记录': {
        'pos': (3500, 500),
        'attrs': ['饮食记录id', '记录值', '创建时间', '记录时间', '记录食物', '食物单位', '记录人'],
        'pk': '饮食记录id',
    },
    '食谱': {
        'pos': (5200, 500),
        'attrs': ['食谱id', '创建时间', '标题', '封面', '详细图', '内容', '浏览量', '视频路径', '审核人', '发布人', '审核时间', '审核状态枚举', '审核回复'],
        'pk': '食谱id',
    },
    '健康知识分类': {
        'pos': (7200, 500),
        'attrs': ['健康知识分类id', '显示顺序', '创建时间', '分类名称'],
        'pk': '健康知识分类id',
    },
    '健康指标分类': {
        'pos': (700, 2200),
        'attrs': ['健康指标分类id', '是否公用', '创建时间', '所属人', '分类名称'],
        'pk': '健康指标分类id',
    },
    '健康指标': {
        'pos': (2100, 2200),
        'attrs': ['健康指标id', '指标归类', '创建时间', '阈值', '指标名称', '是否公用', '所属人', '封面', '描述内容'],
        'pk': '健康指标id',
    },
    '用户': {
        'pos': (3800, 2200),
        'attrs': ['用户id', 'OpenId', '创建时间', '账号', '邮箱', '名称', '出生年月', '手机号码', '角色', '头像', '密码', '性别'],
        'pk': '用户id',
    },
    '收藏记录': {
        'pos': (5600, 2200),
        'attrs': ['收藏记录id', '关联资源Id', '创建时间', '收藏类型', '收藏人'],
        'pk': '收藏记录id',
    },
    '健康知识': {
        'pos': (7200, 2200),
        'attrs': ['健康知识id', '创建时间', '标题', '分类', '封面', '发布人', '内容', '浏览量', '审核状态枚举', '审核时间', '审核人', '审核回复'],
        'pk': '健康知识id',
    },
    '健康指标记录': {
        'pos': (1200, 3900),
        'attrs': ['健康指标记录id', '是否异常', '创建时间', '记录值', '指标分类', '记录时间', '健康指标', '记录人'],
        'pk': '健康指标记录id',
    },
    '营养师': {
        'pos': (3800, 3900),
        'attrs': ['营养师id', '用户', '真实姓名', '头像', '性别', '证书编号', '证书图片', '工作年限', '擅长领域', '简介', '是否认证', '是否在线', '咨询价格', '总订单数', '平均评分', '审核状态', '审核回复'],
        'pk': '营养师id',
    },
    '营养师评价': {
        'pos': (6200, 3900),
        'attrs': ['评价id', '响应速度', '咨询订单', '专业水平', '营养师', '服务态度', '用户', '评价内容', '评分'],
        'pk': '评价id',
    },
}

# Relationships: (entity1, entity2, label, card1, card2)
relationships = [
    ('食物类型', '食物单位', '包含', '1', 'n'),
    ('食物类型', '饮食记录', '记录食物', '1', 'n'),
    ('食物单位', '饮食记录', '使用单位', '1', 'n'),
    ('用户', '饮食记录', '记录饮食', '1', 'n'),
    ('用户', '收藏记录', '收藏', '1', 'n'),
    ('用户', '健康指标分类', '拥有分类', '1', 'n'),
    ('用户', '食谱', '发布', '1', 'n'),
    ('用户', '健康知识', '发布知识', '1', 'n'),
    ('用户', '营养师', '关联', '1', '1'),
    ('用户', '营养师评价', '评价', '1', 'n'),
    ('用户', '健康指标', '拥有指标', '1', 'n'),
    ('用户', '健康指标记录', '记录指标', '1', 'n'),
    ('健康指标分类', '健康指标', '归类', '1', 'n'),
    ('健康指标分类', '健康指标记录', '分类记录', '1', 'n'),
    ('健康指标', '健康指标记录', '指标记录', '1', 'n'),
    ('健康知识分类', '健康知识', '分类', '1', 'n'),
    ('营养师', '营养师评价', '被评价', '1', 'n'),
]

# ========== XML GENERATION ==========

cell_id = 2

def next_id():
    global cell_id
    cell_id += 1
    return str(cell_id)

def escape_xml(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

cells = []

def add_entity(name, x, y, w=120, h=40):
    eid = next_id()
    cells.append(f'        <mxCell id="{eid}" value="{escape_xml(name)}" '
                 f'style="shape=rectangle;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#000000;fontStyle=1;fontSize=13;fontFamily=Microsoft YaHei;" '
                 f'vertex="1" parent="1">\n'
                 f'          <mxGeometry x="{x - w//2}" y="{y - h//2}" width="{w}" height="{h}" as="geometry"/>\n'
                 f'        </mxCell>')
    return eid

def add_attribute(name, x, y, is_pk=False, w=90, h=28):
    aid = next_id()
    underline = "text-decoration:underline;" if is_pk else ""
    text_len = len(name)
    if text_len > 4:
        w = max(w, text_len * 16)
    cells.append(f'        <mxCell id="{aid}" value="{escape_xml(name)}" '
                 f'style="ellipse;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#000000;fontSize=10;fontFamily=Microsoft YaHei;fontStyle=0;verticalAlign=middle;{underline}" '
                 f'vertex="1" parent="1">\n'
                 f'          <mxGeometry x="{x - w//2}" y="{y - h//2}" width="{w}" height="{h}" as="geometry"/>\n'
                 f'        </mxCell>')
    return aid

def add_relationship(name, x, y, w=100, h=50):
    rid = next_id()
    text_len = len(name)
    if text_len > 3:
        w = max(w, text_len * 20)
    cells.append(f'        <mxCell id="{rid}" value="{escape_xml(name)}" '
                 f'style="rhombus;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#000000;fontSize=11;fontFamily=Microsoft YaHei;fontStyle=0;" '
                 f'vertex="1" parent="1">\n'
                 f'          <mxGeometry x="{x - w//2}" y="{y - h//2}" width="{w}" height="{h}" as="geometry"/>\n'
                 f'        </mxCell>')
    return rid

def add_edge(source_id, target_id, label=""):
    eid = next_id()
    label_attr = f'value="{escape_xml(label)}"' if label else 'value=""'
    cells.append(f'        <mxCell id="{eid}" {label_attr} '
                 f'style="endArrow=none;html=1;strokeColor=#000000;fontFamily=Microsoft YaHei;fontSize=11;fontStyle=1;" '
                 f'edge="1" source="{source_id}" target="{target_id}" parent="1">\n'
                 f'          <mxGeometry relative="1" as="geometry"/>\n'
                 f'        </mxCell>')
    return eid

# ========== BUILD DIAGRAM ==========

entity_ids = {}

for ename, edata in entities.items():
    ex, ey = edata['pos']
    attrs = edata['attrs']
    pk = edata['pk']

    ew = max(120, len(ename) * 18)
    eid = add_entity(ename, ex, ey, ew, 40)
    entity_ids[ename] = eid

    n = len(attrs)
    radius = max(170, n * 22)

    start_angle = -math.pi / 2
    for i, attr in enumerate(attrs):
        angle = start_angle + (2 * math.pi * i / n)
        ax = ex + radius * math.cos(angle)
        ay = ey + radius * math.sin(angle)
        is_pk = (attr == pk)
        aid = add_attribute(attr, ax, ay, is_pk)
        add_edge(eid, aid)

# Add relationships
for e1_name, e2_name, rel_name, card1, card2 in relationships:
    e1_pos = entities[e1_name]['pos']
    e2_pos = entities[e2_name]['pos']

    mid_x = (e1_pos[0] + e2_pos[0]) / 2
    mid_y = (e1_pos[1] + e2_pos[1]) / 2

    # Offset if midpoint collides with an entity center
    for ename, edata in entities.items():
        ep = edata['pos']
        if abs(mid_x - ep[0]) < 80 and abs(mid_y - ep[1]) < 80 and ename != e1_name and ename != e2_name:
            mid_y -= 60
            mid_x += 50

    rid = add_relationship(rel_name, mid_x, mid_y)
    add_edge(entity_ids[e1_name], rid, card1)
    add_edge(rid, entity_ids[e2_name], card2)

# ========== OUTPUT XML ==========

xml_header = '''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" modified="2026-04-22" agent="Antigravity" version="24.0.0" type="device">
  <diagram name="ER图" id="er_diagram_health">
    <mxGraphModel dx="2000" dy="1500" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" pageWidth="10000" pageHeight="6000" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
'''

xml_footer = '''      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(r'd:\grok2api\er_diagram.drawio', 'w', encoding='utf-8') as f:
    f.write(xml_header)
    for cell in cells:
        f.write(cell + '\n')
    f.write(xml_footer)

print(f"ER diagram generated: d:\\grok2api\\er_diagram.drawio")
print(f"Total cells: {cell_id}")
print(f"Entities: {len(entities)}")
print(f"Relationships: {len(relationships)}")
