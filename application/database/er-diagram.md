# Entity-Relationship (ER) Diagram — SBSM Database

> **Visual SVG**: [er-diagram.svg](file:///C:/Users/vsona/.gemini/antigravity/scratch/Smart-Building-Service-Management/design/diagrams/er-diagram.svg)

```mermaid
erDiagram
    USERS ||--o{ MAINTENANCE_REQUESTS : "submits (requester_id)"
    USERS ||--o| TECHNICIANS : "extends (user_id)"
    USERS ||--o{ ASSIGNMENTS : "assigns (assigned_by)"
    USERS ||--o{ STATUS_HISTORY : "audits (changed_by)"
    USERS ||--o{ NOTIFICATIONS : "receives (user_id)"

    BUILDINGS ||--|{ FLOORS : "contains (building_id)"
    BUILDINGS ||--o{ MAINTENANCE_REQUESTS : "located_in (building_id)"
    FLOORS ||--o{ MAINTENANCE_REQUESTS : "floor_of (floor_id)"
    ISSUE_CATEGORIES ||--o{ MAINTENANCE_REQUESTS : "classifies (category_id)"
    SLA_RULES ||--o{ MAINTENANCE_REQUESTS : "governs (priority)"

    TECHNICIANS ||--o{ MAINTENANCE_REQUESTS : "assigned_to (assigned_technician_id)"
    TECHNICIANS ||--o{ ASSIGNMENTS : "dispatched_in (technician_id)"
    TECHNICIANS ||--o{ RESOLUTION_RECORDS : "completes (technician_id)"

    MAINTENANCE_REQUESTS ||--o{ ASSIGNMENTS : "has_history"
    MAINTENANCE_REQUESTS ||--|{ STATUS_HISTORY : "tracks_lifecycle"
    MAINTENANCE_REQUESTS ||--o| RESOLUTION_RECORDS : "resolved_by"
    MAINTENANCE_REQUESTS ||--o{ NOTIFICATIONS : "triggers"
```
