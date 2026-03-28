ALL_TOOLS = [
    # ── NAVIGATION TOOLS ─────────────────────────────────────
    {
        "name": "navigate_to_page",
        "description": "Navigate the user to any page in the app",
        "input_schema": {
            "type": "object",
            "properties": {
                "page": {
                    "type": "string",
                    "enum": ["home", "map", "indoor_map", "feedback", "settings", "admin", "onboarding", "login"]
                }
            },
            "required": ["page"]
        }
    },
    {
        "name": "navigate_to_building",
        "description": "Set destination to a building and draw route on map",
        "input_schema": {
            "type": "object",
            "properties": {
                "building_name": {"type": "string"},
                "mode": {
                    "type": "string",
                    "enum": ["walking", "wheelchair", "blind"]
                }
            },
            "required": ["building_name", "mode"]
        }
    },
    {
        "name": "navigate_to_room",
        "description": "Draw indoor route to a specific room",
        "input_schema": {
            "type": "object",
            "properties": {
                "room_name": {"type": "string"},
                "building": {"type": "string"},
                "floor": {"type": "integer"}
            },
            "required": ["room_name", "building", "floor"]
        }
    },
    {
        "name": "switch_floor",
        "description": "Switch the indoor map to a different floor",
        "input_schema": {
            "type": "object",
            "properties": {
                "floor": {"type": "integer"}
            },
            "required": ["floor"]
        }
    },
    {
        "name": "start_navigation",
        "description": "Start turn by turn navigation on current route",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "stop_navigation",
        "description": "Stop current navigation and clear the route",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "recalculate_route",
        "description": "Recalculate route avoiding a specific zone",
        "input_schema": {
            "type": "object",
            "properties": {
                "avoid_zone": {"type": "string"}
            }
        }
    },
    {
        "name": "simulate_navigation",
        "description": "Run the demo animation of user moving along route",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },

    # ── MAP TOOLS ────────────────────────────────────────────
    {
        "name": "filter_buildings",
        "description": "Filter map markers by accessibility criteria",
        "input_schema": {
            "type": "object",
            "properties": {
                "min_score": {"type": "integer"},
                "has_lift": {"type": "boolean"},
                "wheelchair_accessible": {"type": "boolean"},
                "show_all": {"type": "boolean"}
            }
        }
    },
    {
        "name": "highlight_building",
        "description": "Highlight a specific building on the map",
        "input_schema": {
            "type": "object",
            "properties": {
                "building_name": {"type": "string"}
            },
            "required": ["building_name"]
        }
    },
    {
        "name": "zoom_map",
        "description": "Zoom the map to a specific level or location",
        "input_schema": {
            "type": "object",
            "properties": {
                "zoom_level": {"type": "integer"},
                "center_on": {"type": "string"}
            }
        }
    },
    {
        "name": "show_building_info",
        "description": "Show the info popup for a specific building",
        "input_schema": {
            "type": "object",
            "properties": {
                "building_name": {"type": "string"}
            },
            "required": ["building_name"]
        }
    },

    # ── FORM TOOLS ───────────────────────────────────────────
    {
        "name": "fill_form_field",
        "description": "Fill a specific field in any open form",
        "input_schema": {
            "type": "object",
            "properties": {
                "form_id": {"type": "string"},
                "field_name": {"type": "string"},
                "value": {"type": "string"}
            },
            "required": ["form_id", "field_name", "value"]
        }
    },
    {
        "name": "submit_form",
        "description": "Submit the currently open form",
        "input_schema": {
            "type": "object",
            "properties": {
                "form_id": {"type": "string"}
            },
            "required": ["form_id"]
        }
    },
    {
        "name": "clear_form",
        "description": "Clear all fields in the currently open form",
        "input_schema": {
            "type": "object",
            "properties": {
                "form_id": {"type": "string"}
            },
            "required": ["form_id"]
        }
    },
    {
        "name": "open_form",
        "description": "Open a specific form on the current page",
        "input_schema": {
            "type": "object",
            "properties": {
                "form_type": {
                    "type": "string",
                    "enum": ["feedback", "obstacle_report", "hazard_report", "accessibility_audit", "contact"]
                }
            },
            "required": ["form_type"]
        }
    },

    # ── DATA TOOLS ───────────────────────────────────────────
    {
        "name": "get_building_data",
        "description": "Fetch accessibility data for a building",
        "input_schema": {
            "type": "object",
            "properties": {
                "building_name": {"type": "string"}
            },
            "required": ["building_name"]
        }
    },
    {
        "name": "get_floor_issues",
        "description": "Get all reported issues for a floor",
        "input_schema": {
            "type": "object",
            "properties": {
                "building": {"type": "string"},
                "floor": {"type": "integer"}
            },
            "required": ["building", "floor"]
        }
    },
    {
        "name": "get_feedback_summary",
        "description": "Fetch and summarize feedback from the database",
        "input_schema": {
            "type": "object",
            "properties": {
                "date_range": {
                    "type": "string",
                    "enum": ["today", "this_week", "this_month", "all_time"]
                },
                "building": {"type": "string"}
            },
            "required": ["date_range"]
        }
    },
    {
        "name": "get_hazard_list",
        "description": "Get all active or historical hazards",
        "input_schema": {
            "type": "object",
            "properties": {
                "building": {"type": "string"},
                "floor": {"type": "integer"},
                "status": {
                    "type": "string",
                    "enum": ["active", "cleared", "all"]
                }
            },
            "required": ["building", "status"]
        }
    },
    {
        "name": "get_route_data",
        "description": "Get details about the current or a requested route",
        "input_schema": {
            "type": "object",
            "properties": {
                "origin": {"type": "string"},
                "destination": {"type": "string"},
                "mode": {
                    "type": "string",
                    "enum": ["wheelchair", "blind", "standard"]
                }
            },
            "required": ["origin", "destination", "mode"]
        }
    },

    # ── CONTENT GENERATION TOOLS ─────────────────────────────
    {
        "name": "generate_text",
        "description": "Generate any written content using AI",
        "input_schema": {
            "type": "object",
            "properties": {
                "content_type": {
                    "type": "string",
                    "enum": ["building_description", "room_description", "obstacle_report", "feedback_message", "accessibility_audit", "weekly_report", "improvement_suggestions", "route_summary", "hazard_summary", "custom"]
                },
                "subject": {"type": "string"},
                "additional_context": {"type": "string"},
                "tone": {
                    "type": "string",
                    "enum": ["formal", "simple", "urgent"]
                }
            },
            "required": ["content_type", "subject"]
        }
    },
    {
        "name": "generate_list",
        "description": "Generate and display a list on screen",
        "input_schema": {
            "type": "object",
            "properties": {
                "list_type": {"type": "string"},
                "data_source": {"type": "string"},
                "display_on_screen": {"type": "boolean"}
            },
            "required": ["list_type", "data_source", "display_on_screen"]
        }
    },
    {
        "name": "generate_report",
        "description": "Generate a full structured report",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_type": {
                    "type": "string",
                    "enum": ["weekly", "floor_audit", "building_audit", "hazard_summary", "feedback_analysis"]
                },
                "subject": {"type": "string"},
                "date_range": {"type": "string"}
            },
            "required": ["report_type", "subject"]
        }
    },

    # ── DISPLAY TOOLS ────────────────────────────────────────
    {
        "name": "show_on_screen",
        "description": "Display any generated content on screen",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string"},
                "display_type": {
                    "type": "string",
                    "enum": ["modal", "card", "toast", "panel", "inline"]
                },
                "title": {"type": "string"}
            },
            "required": ["content", "display_type"]
        }
    },
    {
        "name": "highlight_element",
        "description": "Highlight a specific UI element on screen",
        "input_schema": {
            "type": "object",
            "properties": {
                "element_id": {"type": "string"},
                "color": {"type": "string"},
                "duration_seconds": {"type": "integer"}
            },
            "required": ["element_id"]
        }
    },
    {
        "name": "scroll_to_section",
        "description": "Scroll the page to a specific section",
        "input_schema": {
            "type": "object",
            "properties": {
                "section": {"type": "string"}
            },
            "required": ["section"]
        }
    },
    {
        "name": "copy_to_clipboard",
        "description": "Copy generated content to clipboard",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string"}
            },
            "required": ["content"]
        }
    },

    # ── HAZARD TOOLS ─────────────────────────────────────────
    {
        "name": "report_hazard",
        "description": "Create and broadcast a new hazard report",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["vehicle", "wet_floor", "construction", "crowd", "blocked_path", "fire", "medical", "unknown"]
                },
                "zone": {"type": "string"},
                "description": {"type": "string"},
                "severity": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"]
                }
            },
            "required": ["category", "zone", "description", "severity"]
        }
    },
    {
        "name": "confirm_hazard",
        "description": "Confirm an existing hazard report",
        "input_schema": {
            "type": "object",
            "properties": {
                "hazard_id": {"type": "string"}
            },
            "required": ["hazard_id"]
        }
    },
    {
        "name": "clear_hazard",
        "description": "Mark a hazard as resolved (security only)",
        "input_schema": {
            "type": "object",
            "properties": {
                "hazard_id": {"type": "string"}
            },
            "required": ["hazard_id"]
        }
    },
    {
        "name": "broadcast_alert",
        "description": "Send a custom alert to all users on a floor",
        "input_schema": {
            "type": "object",
            "properties": {
                "message": {"type": "string"},
                "floor": {"type": "integer"},
                "severity": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"]
                }
            },
            "required": ["message", "floor", "severity"]
        }
    },

    # ── SETTINGS TOOLS ───────────────────────────────────────
    {
        "name": "change_accessibility_profile",
        "description": "Switch the user's accessibility profile",
        "input_schema": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "string",
                    "enum": ["blind", "deaf", "wheelchair", "standard"]
                }
            },
            "required": ["profile"]
        }
    },
    {
        "name": "toggle_high_contrast",
        "description": "Turn high contrast mode on or off",
        "input_schema": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean"}
            },
            "required": ["enabled"]
        }
    },
    {
        "name": "toggle_vibration",
        "description": "Turn vibration alerts on or off",
        "input_schema": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean"}
            },
            "required": ["enabled"]
        }
    },
    {
        "name": "change_text_size",
        "description": "Increase or decrease text size",
        "input_schema": {
            "type": "object",
            "properties": {
                "size": {
                    "type": "string",
                    "enum": ["small", "medium", "large", "extra_large"]
                }
            },
            "required": ["size"]
        }
    },
    {
        "name": "toggle_voice",
        "description": "Turn the voice engine on or off",
        "input_schema": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean"}
            },
            "required": ["enabled"]
        }
    },

    # ── AUTH TOOLS ───────────────────────────────────────────
    {
        "name": "sign_out",
        "description": "Log the current user out of the application",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },

    # ── VOICE TOOLS ──────────────────────────────────────────
    {
        "name": "speak_text",
        "description": "Speak any text aloud using text to speech",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "priority": {
                    "type": "string",
                    "enum": ["normal", "high"]
                }
            },
            "required": ["text"]
        }
    },
    {
        "name": "repeat_last",
        "description": "Repeat the last spoken instruction or response",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "set_speech_rate",
        "description": "Change how fast the voice speaks",
        "input_schema": {
            "type": "object",
            "properties": {
                "rate": {"type": "number"}
            },
            "required": ["rate"]
        }
    },

    # ── ADMIN TOOLS (admin users only) ───────────────────────
    {
        "name": "generate_admin_report",
        "description": "Generate a report for the admin dashboard",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_type": {"type": "string"},
                "date_range": {"type": "string"}
            },
            "required": ["report_type", "date_range"]
        }
    },
    {
        "name": "update_building_score",
        "description": "Update the accessibility score for a building",
        "input_schema": {
            "type": "object",
            "properties": {
                "building_name": {"type": "string"},
                "new_score": {"type": "integer"}
            },
            "required": ["building_name", "new_score"]
        }
    },
    {
        "name": "send_security_alert",
        "description": "Send an alert to the security team",
        "input_schema": {
            "type": "object",
            "properties": {
                "message": {"type": "string"},
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"]
                }
            },
            "required": ["message", "priority"]
        }
    }
]
