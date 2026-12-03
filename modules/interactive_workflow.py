"""
Interactive Workflow Visualization Component.
Generates an interactive, responsive HTML/JS canvas visualization for Streamlit
powered by Vis.js Network with:
- Custom node styles by type: Phases (Indigo), Tasks (Sky Blue), Decisions (Amber Diamond), Deliverables (Emerald)
- Directed dependency arrows and decision branch labels
- Pan, zoom, and fit-to-screen controls
- Interactive node click that reveals a detailed Inspector Drawer (description, inputs/outputs, tools, acceptance criteria, risks)
- Phase-filter pills to focus on specific project phases
- Legend explaining node symbols and colors
- Direct "Export as PNG" download button
"""
import json
from typing import List, Dict, Any, Optional
from modules.workflow_models import WorkflowNode, WorkflowEdge


def render_interactive_workflow_html(
    nodes: Any,
    edges: Optional[List[WorkflowEdge]] = None,
    height: int = 680,
    theme: str = "dark"
) -> str:
    """
    Constructs an interactive self-contained HTML/JS visualization bundle
    for rendering via streamlit.components.v1.html.
    Accepts either (nodes, edges) or a CompleteProposalData object.
    """
    if edges is None:
        if hasattr(nodes, "workflow_nodes"):
            edges = getattr(nodes, "workflow_edges", [])
            nodes = getattr(nodes, "workflow_nodes", [])
        else:
            edges = []
    # Prepare vis.js nodes and edges
    vis_nodes = []
    nodes_detail_map = {}
    phases_set = []

    for n in nodes:
        node_dict = n.to_dict() if hasattr(n, "to_dict") else dict(n)
        nid = str(node_dict["id"])
        ntype = str(node_dict.get("type", "task")).lower()
        phase = str(node_dict.get("phase", "General"))
        if phase not in phases_set:
            phases_set.append(phase)

        nodes_detail_map[nid] = node_dict

        # Style by node type
        if ntype == "phase":
            shape = "box"
            color = {
                "background": "#312E81",  # indigo-900
                "border": "#6366F1",      # indigo-500
                "highlight": {"background": "#3730A3", "border": "#818CF8"},
                "hover": {"background": "#3730A3", "border": "#A5B4FC"}
            }
            font = {"color": "#FFFFFF", "size": 15, "face": "Plus Jakarta Sans, Inter, sans-serif", "bold": "bold"}
            border_width = 3
            level_offset = 0
        elif ntype == "decision":
            shape = "diamond"
            color = {
                "background": "#78350F",  # amber-900
                "border": "#F59E0B",      # amber-500
                "highlight": {"background": "#92400E", "border": "#FBBF24"},
                "hover": {"background": "#92400E", "border": "#FDE68A"}
            }
            font = {"color": "#FEF3C7", "size": 13, "face": "Plus Jakarta Sans, Inter, sans-serif", "bold": "bold"}
            border_width = 2
            level_offset = 1
        elif ntype == "deliverable":
            shape = "box"
            color = {
                "background": "#064E3B",  # emerald-900
                "border": "#10B981",      # emerald-500
                "highlight": {"background": "#065F46", "border": "#34D399"},
                "hover": {"background": "#065F46", "border": "#6EE7B7"}
            }
            font = {"color": "#FFFFFF", "size": 14, "face": "Plus Jakarta Sans, Inter, sans-serif", "bold": "bold"}
            border_width = 2
            level_offset = 2
        else:  # 'task'
            shape = "box"
            color = {
                "background": "#0C4A6E",  # sky-900
                "border": "#0284C7",      # sky-500
                "highlight": {"background": "#075985", "border": "#38BDF8"},
                "hover": {"background": "#075985", "border": "#7DD3FC"}
            }
            font = {"color": "#F0F9FF", "size": 13, "face": "Plus Jakarta Sans, Inter, sans-serif"}
            border_width = 2
            level_offset = 1

        label_wrapped = f" {node_dict.get('title', 'Task')} "
        # Format title cleanly
        vis_nodes.append({
            "id": nid,
            "label": label_wrapped,
            "shape": shape,
            "color": color,
            "font": font,
            "borderWidth": border_width,
            "margin": 12,
            "phase": phase,
            "node_type": ntype,
            "shadow": {"enabled": True, "color": "rgba(0,0,0,0.35)", "size": 6, "x": 2, "y": 3},
        })

    vis_edges = []
    for e in edges:
        edge_dict = e.to_dict() if hasattr(e, "to_dict") else dict(e)
        condition = edge_dict.get("condition")
        label = edge_dict.get("label", "")
        if condition and condition not in label:
            label = f"{label} ({condition})" if label else condition

        edge_color = "#38BDF8"
        if condition and any(w in condition.lower() for w in ["yes", "approved"]):
            edge_color = "#10B981"
        elif condition and any(w in condition.lower() for w in ["no", "rework", "retry", "fail"]):
            edge_color = "#F43F5E"

        vis_edges.append({
            "from": str(edge_dict["source"]),
            "to": str(edge_dict["target"]),
            "arrows": {"to": {"enabled": True, "scaleFactor": 1.1}},
            "label": label,
            "font": {"color": "#94A3B8", "size": 11, "align": "horizontal", "background": "rgba(15, 23, 42, 0.75)"},
            "color": {"color": edge_color, "highlight": "#60A5FA", "hover": "#93C5FD"},
            "width": 2,
            "smooth": {"type": "cubicBezier", "roundness": 0.5}
        })

    nodes_json = json.dumps(vis_nodes)
    edges_json = json.dumps(vis_edges)
    details_json = json.dumps(nodes_detail_map)
    phases_json = json.dumps(phases_set)

    html_code = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Interactive Project Workflow</title>
  <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    body {{
      background-color: #0F172A;
      color: #F8FAFC;
      overflow: hidden;
      width: 100vw;
      height: 100vh;
      display: flex;
      flex-direction: column;
    }}
    /* Toolbar header */
    .workflow-toolbar {{
      background: rgba(15, 23, 42, 0.95);
      border-bottom: 1px solid rgba(148, 163, 184, 0.15);
      padding: 10px 16px;
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      z-index: 10;
    }}
    .toolbar-title {{
      font-size: 14px;
      font-weight: 700;
      color: #38BDF8;
      display: flex;
      align-items: center;
      gap: 6px;
      margin-right: 12px;
    }}
    .btn {{
      background: #1E293B;
      color: #E2E8F0;
      border: 1px solid rgba(148, 163, 184, 0.25);
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.2s ease;
    }}
    .btn:hover {{
      background: #334155;
      border-color: #38BDF8;
      color: #FFFFFF;
    }}
    .btn-primary {{
      background: #0284C7;
      border-color: #0284C7;
      color: #FFFFFF;
    }}
    .btn-primary:hover {{
      background: #0369A1;
    }}
    .phase-pill {{
      background: rgba(30, 41, 59, 0.6);
      border: 1px solid rgba(148, 163, 184, 0.2);
      color: #94A3B8;
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .phase-pill:hover, .phase-pill.active {{
      background: rgba(2, 132, 199, 0.2);
      border-color: #38BDF8;
      color: #38BDF8;
    }}

    /* Legend bar */
    .legend-bar {{
      display: flex;
      align-items: center;
      gap: 16px;
      margin-left: auto;
      font-size: 11px;
      color: #94A3B8;
    }}
    .legend-item {{
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .legend-dot {{
      width: 10px;
      height: 10px;
      border-radius: 3px;
    }}
    .dot-phase {{ background: #6366F1; }}
    .dot-task {{ background: #0284C7; }}
    .dot-decision {{ background: #F59E0B; transform: rotate(45deg); width: 8px; height: 8px; }}
    .dot-deliverable {{ background: #10B981; }}

    /* Canvas and Drawer container */
    .main-viewport {{
      position: relative;
      flex: 1;
      width: 100%;
      height: 100%;
      overflow: hidden;
    }}
    #network-canvas {{
      width: 100%;
      height: 100%;
      background: radial-gradient(circle at 50% 50%, #1E293B 0%, #0F172A 100%);
    }}

    /* Detail Drawer Panel */
    .detail-drawer {{
      position: absolute;
      top: 14px;
      right: 14px;
      width: 380px;
      max-height: calc(100% - 28px);
      background: rgba(15, 23, 42, 0.96);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(56, 189, 248, 0.3);
      border-radius: 12px;
      box-shadow: 0 16px 36px rgba(0, 0, 0, 0.5);
      padding: 20px;
      overflow-y: auto;
      transform: translateX(410px);
      transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
      z-index: 20;
    }}
    .detail-drawer.open {{
      transform: translateX(0);
    }}
    .drawer-header {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 12px;
      padding-bottom: 10px;
      border-bottom: 1px solid rgba(148, 163, 184, 0.2);
    }}
    .drawer-title {{
      font-size: 16px;
      font-weight: 700;
      color: #FFFFFF;
      line-height: 1.3;
    }}
    .close-btn {{
      background: none;
      border: none;
      color: #94A3B8;
      font-size: 18px;
      cursor: pointer;
      line-height: 1;
      padding: 2px 6px;
      border-radius: 4px;
    }}
    .close-btn:hover {{
      color: #FFFFFF;
      background: rgba(255, 255, 255, 0.1);
    }}
    .badge-pill {{
      display: inline-block;
      padding: 3px 8px;
      border-radius: 9999px;
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 10px;
    }}
    .badge-phase {{ background: rgba(99, 102, 241, 0.25); color: #A5B4FC; border: 1px solid #6366F1; }}
    .badge-task {{ background: rgba(2, 132, 199, 0.25); color: #7DD3FC; border: 1px solid #0284C7; }}
    .badge-decision {{ background: rgba(245, 158, 11, 0.25); color: #FCD34D; border: 1px solid #F59E0B; }}
    .badge-deliverable {{ background: rgba(16, 185, 129, 0.25); color: #6EE7B7; border: 1px solid #10B981; }}

    .drawer-section {{
      margin-top: 14px;
    }}
    .drawer-label {{
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: #38BDF8;
      margin-bottom: 4px;
    }}
    .drawer-text {{
      font-size: 13px;
      color: #CBD5E1;
      line-height: 1.5;
    }}
    .drawer-list {{
      list-style-type: none;
      padding-left: 0;
      margin-top: 4px;
    }}
    .drawer-list li {{
      font-size: 12px;
      color: #E2E8F0;
      padding: 3px 0;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .drawer-list li::before {{
      content: "•";
      color: #38BDF8;
      font-weight: bold;
    }}
    .tag-container {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 6px;
    }}
    .tech-tag {{
      background: rgba(30, 41, 59, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.3);
      color: #93C5FD;
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 4px;
    }}
    .empty-hint {{
      position: absolute;
      bottom: 14px;
      left: 14px;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(148, 163, 184, 0.2);
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 11px;
      color: #94A3B8;
      pointer-events: none;
    }}
  </style>
</head>
<body>

  <!-- Controls Toolbar -->
  <div class="workflow-toolbar">
    <div class="toolbar-title">
      <span>⚡</span>
      <span>Interactive Workflow Diagram</span>
    </div>

    <!-- Navigation buttons -->
    <button class="btn" onclick="zoomIn()" title="Zoom In">🔍 +</button>
    <button class="btn" onclick="zoomOut()" title="Zoom Out">🔍 -</button>
    <button class="btn" onclick="fitNetwork()" title="Fit to Screen">🎯 Fit View</button>
    <button class="btn btn-primary" onclick="exportDiagramPNG()" title="Export high-resolution diagram image">📥 Export PNG</button>

    <!-- Phase Filter Pills -->
    <div id="phase-filters" style="display: flex; gap: 6px; flex-wrap: wrap; margin-left: 10px;">
      <span class="phase-pill active" onclick="filterByPhase('ALL')">All Phases</span>
    </div>

    <!-- Legend -->
    <div class="legend-bar">
      <div class="legend-item"><div class="legend-dot dot-phase"></div><span>Phase</span></div>
      <div class="legend-item"><div class="legend-dot dot-task"></div><span>Task</span></div>
      <div class="legend-item"><div class="legend-dot dot-decision"></div><span>Decision</span></div>
      <div class="legend-item"><div class="legend-dot dot-deliverable"></div><span>Deliverable</span></div>
    </div>
  </div>

  <!-- Canvas and Details Drawer -->
  <div class="main-viewport">
    <div id="network-canvas"></div>
    <div class="empty-hint">💡 Click any workflow node to inspect full tasks, inputs/outputs, tools, and acceptance criteria.</div>

    <!-- Inspector Drawer -->
    <div id="detail-drawer" class="detail-drawer">
      <div class="drawer-header">
        <div>
          <span id="drawer-badge" class="badge-pill badge-task">Task</span>
          <h3 id="drawer-title" class="drawer-title">Node Title</h3>
        </div>
        <button class="close-btn" onclick="closeDrawer()">&times;</button>
      </div>

      <div class="drawer-section">
        <div class="drawer-label">Phase & Timeline</div>
        <div id="drawer-phase" class="drawer-text" style="color: #93C5FD; font-weight: 600;">Phase 1</div>
        <div id="drawer-duration" class="drawer-text" style="font-size: 11px; color: #94A3B8;">Duration: 2-3 Days</div>
      </div>

      <div class="drawer-section">
        <div class="drawer-label">Description</div>
        <p id="drawer-description" class="drawer-text">Detailed explanation of this execution node.</p>
      </div>

      <div id="drawer-tasks-container" class="drawer-section">
        <div class="drawer-label">Specific Tasks</div>
        <ul id="drawer-tasks" class="drawer-list"></ul>
      </div>

      <div id="drawer-tech-container" class="drawer-section">
        <div class="drawer-label">Technologies & Tools</div>
        <div id="drawer-technologies" class="tag-container"></div>
      </div>

      <div id="drawer-acceptance-container" class="drawer-section">
        <div class="drawer-label">Acceptance Criteria</div>
        <p id="drawer-acceptance" class="drawer-text" style="color: #6EE7B7; font-size: 12px;"></p>
      </div>

      <div id="drawer-io-container" class="drawer-section">
        <div class="drawer-label">Inputs & Deliverables</div>
        <div style="font-size: 12px; color: #CBD5E1; margin-bottom: 4px;"><strong>Inputs:</strong> <span id="drawer-inputs"></span></div>
        <div style="font-size: 12px; color: #CBD5E1;"><strong>Outputs:</strong> <span id="drawer-outputs"></span></div>
      </div>

      <div id="drawer-risks-container" class="drawer-section">
        <div class="drawer-label">Potential Risks & Mitigation</div>
        <p id="drawer-risks" class="drawer-text" style="color: #FCD34D; font-size: 12px;"></p>
      </div>

      <div id="drawer-client-container" class="drawer-section">
        <div class="drawer-label">Required Client Inputs</div>
        <p id="drawer-client" class="drawer-text" style="font-size: 12px;"></p>
      </div>
    </div>
  </div>

  <script type="text/javascript">
    const rawNodes = {nodes_json};
    const rawEdges = {edges_json};
    const detailsMap = {details_json};
    const phases = {phases_json};

    let network = null;
    let nodesDataSet = new vis.DataSet(rawNodes);
    let edgesDataSet = new vis.DataSet(rawEdges);

    // Initialize Phase Filters in Toolbar
    const filterContainer = document.getElementById("phase-filters");
    phases.forEach(phase => {{
      const pill = document.createElement("span");
      pill.className = "phase-pill";
      // Clean display name (e.g. "Phase 1: Discovery" -> "Phase 1")
      pill.innerText = phase.split(":")[0];
      pill.title = phase;
      pill.onclick = () => filterByPhase(phase, pill);
      filterContainer.appendChild(pill);
    }});

    function filterByPhase(targetPhase, clickedElement) {{
      document.querySelectorAll(".phase-pill").forEach(p => p.classList.remove("active"));
      if (clickedElement) {{
        clickedElement.classList.add("active");
      }} else {{
        document.querySelector(".phase-pill").classList.add("active");
      }}

      if (targetPhase === "ALL") {{
        nodesDataSet.clear();
        nodesDataSet.add(rawNodes);
        edgesDataSet.clear();
        edgesDataSet.add(rawEdges);
      }} else {{
        const filteredNodes = rawNodes.filter(n => n.phase === targetPhase);
        const nodeIds = new Set(filteredNodes.map(n => n.id));
        const filteredEdges = rawEdges.filter(e => nodeIds.has(e.from) && nodeIds.has(e.to));

        nodesDataSet.clear();
        nodesDataSet.add(filteredNodes);
        edgesDataSet.clear();
        edgesDataSet.add(filteredEdges);
      }}
      setTimeout(() => fitNetwork(), 150);
    }}

    // Network Configuration with Hierarchical Flow
    const container = document.getElementById("network-canvas");
    const data = {{
      nodes: nodesDataSet,
      edges: edgesDataSet
    }};
    const options = {{
      layout: {{
        hierarchical: {{
          enabled: true,
          direction: "UD", // Top to Bottom
          sortMethod: "directed",
          levelSeparation: 120,
          nodeSpacing: 210,
          treeSpacing: 260
        }}
      }},
      interaction: {{
        hover: true,
        tooltipDelay: 150,
        navigationButtons: false,
        keyboard: true,
        zoomView: true,
        dragView: true
      }},
      physics: {{
        hierarchicalRepulsion: {{
          nodeDistance: 190
        }}
      }}
    }};

    network = new vis.Network(container, data, options);

    // Click handler for Node Details Drawer
    network.on("click", function(params) {{
      if (params.nodes.length > 0) {{
        const nodeId = params.nodes[0];
        showNodeDetails(nodeId);
      }}
    }});

    function showNodeDetails(nodeId) {{
      const d = detailsMap[nodeId];
      if (!d) return;

      const drawer = document.getElementById("detail-drawer");
      const badge = document.getElementById("drawer-badge");
      const ntype = (d.type || "task").toLowerCase();

      badge.className = "badge-pill badge-" + ntype;
      badge.innerText = ntype.toUpperCase();

      document.getElementById("drawer-title").innerText = d.title || "Untitled Step";
      document.getElementById("drawer-phase").innerText = d.phase || "Project Phase";
      document.getElementById("drawer-duration").innerText = d.estimated_duration ? "Estimated Duration: " + d.estimated_duration : "";
      document.getElementById("drawer-description").innerText = d.description || "No description provided.";

      // Tasks list
      const tasksUl = document.getElementById("drawer-tasks");
      tasksUl.innerHTML = "";
      if (d.tasks && d.tasks.length > 0) {{
        document.getElementById("drawer-tasks-container").style.display = "block";
        d.tasks.forEach(t => {{
          const li = document.createElement("li");
          li.innerText = t;
          tasksUl.appendChild(li);
        }});
      }} else {{
        document.getElementById("drawer-tasks-container").style.display = "none";
      }}

      // Technologies tags
      const techDiv = document.getElementById("drawer-technologies");
      techDiv.innerHTML = "";
      if (d.technologies && d.technologies.length > 0) {{
        document.getElementById("drawer-tech-container").style.display = "block";
        d.technologies.forEach(t => {{
          const tag = document.createElement("span");
          tag.className = "tech-tag";
          tag.innerText = t;
          techDiv.appendChild(tag);
        }});
      }} else {{
        document.getElementById("drawer-tech-container").style.display = "none";
      }}

      // Acceptance
      if (d.acceptance_criteria) {{
        document.getElementById("drawer-acceptance-container").style.display = "block";
        document.getElementById("drawer-acceptance").innerText = d.acceptance_criteria;
      }} else {{
        document.getElementById("drawer-acceptance-container").style.display = "none";
      }}

      // Inputs / Outputs
      const inText = (d.inputs && d.inputs.length > 0) ? d.inputs.join(", ") : "None specified";
      const outText = (d.outputs && d.outputs.length > 0) ? d.outputs.join(", ") : "None specified";
      document.getElementById("drawer-inputs").innerText = inText;
      document.getElementById("drawer-outputs").innerText = outText;

      // Risks
      if (d.risks) {{
        document.getElementById("drawer-risks-container").style.display = "block";
        document.getElementById("drawer-risks").innerText = d.risks;
      }} else {{
        document.getElementById("drawer-risks-container").style.display = "none";
      }}

      // Client inputs
      if (d.client_inputs) {{
        document.getElementById("drawer-client-container").style.display = "block";
        document.getElementById("drawer-client").innerText = d.client_inputs;
      }} else {{
        document.getElementById("drawer-client-container").style.display = "none";
      }}

      drawer.classList.add("open");
    }}

    function closeDrawer() {{
      document.getElementById("detail-drawer").classList.remove("open");
    }}

    function zoomIn() {{
      const scale = network.getScale();
      network.moveTo({{ scale: scale * 1.25 }});
    }}

    function zoomOut() {{
      const scale = network.getScale();
      network.moveTo({{ scale: scale * 0.8 }});
    }}

    function fitNetwork() {{
      network.fit({{ animation: {{ duration: 400, easingFunction: "easeInOutQuad" }} }});
    }}

    // Export diagram as high-quality PNG
    function exportDiagramPNG() {{
      closeDrawer();
      setTimeout(() => {{
        fitNetwork();
        setTimeout(() => {{
          const canvas = container.querySelector("canvas");
          if (!canvas) return;
          const imageURI = canvas.toDataURL("image/png");
          const dlLink = document.createElement("a");
          dlLink.download = "Project_Workflow_Diagram.png";
          dlLink.href = imageURI;
          document.body.appendChild(dlLink);
          dlLink.click();
          document.body.removeChild(dlLink);
        }}, 300);
      }}, 100);
    }}

    // Initial fit after rendering
    setTimeout(() => {{
      fitNetwork();
    }}, 400);
  </script>
</body>
</html>
    """
    return html_code
