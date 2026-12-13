

gap_and_evalution_schema = {
          "type": "object",
          "properties": {
                "goal_evaluations": {
                  "type": "array",
                  "items": {
                    "type": "object",
                    "properties": {
                      "goal_id": {"type": "string"},
                      "goal_name":{"type": "string"},
                      "status": {
                          "type": "string",
                          "enum": [
                            "fully_achieved",
                            "partially_achieved",
                            "not_achieved",
                            "not_applicable",
                            "insufficient_evidence"
                          ]
                        },
                      "is_applicable": {"type": "boolean"},
                      "score": {"type": "number"},
                      "achievement_summary": {"type": "string" },
                      "missing_information": {
                          "type": "array",
                          "items": {"type": "string" }
                        },
                      "evidence": {
                          "type": "array",
                          "items": {
                            "type": "object",
                            "properties": {
                                "speaker_name": {"type": "string"},
                                "text": {"type": "string"},
                                "timestamp": {"type": "string"}
                              },
                            "required": ["speaker_name","text","timestamp"]
                          }
                        },
                      "improvement_required": {"type": "string"}
                    },
                    "required": [
                        "goal_id",
                        "goal_name",
                        "status",
                        "is_applicable",
                        "score",
                        "achievement_summary",
                        "missing_information",
                        "evidence",
                        "improvement_required"
                      ]
                  }
                },
                "high_priority_gaps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "goal_id": { "type": "string"},
                            "gap": {"type": "string"},
                            "business_impact": {"type": "string"},
                            "priority": {
                                "type": "string",
                                "enum": [
                                    "high",
                                    "medium",
                                    "low"
                                  ]
                            }
                          },
                        "required": [
                              "goal_id",
                              "gap",
                              "business_impact",
                              "priority"
                        ]
            }
                },
                "overall_assessment": {"type": "string"}
              },
          "required": [
              "goal_evaluations",
              "high_priority_gaps",
              "overall_assessment"
            ]
          }

ai_recommedation_schema = {
      "type": "object",
      "properties": {
          "coaching_summary": {"type": "string"},
          "strengths": {
              "type": "array",
              "items": {
                  "type": "object",
                  "properties": {
                      "strength": {"type": "string"},
                      "explanation": {"type": "string"},
                      "evidence": {
                          "type": "array",
                          "items": {
                              "type": "object",
                              "properties": {
                                  "text": {"type": "string"},
                                  "timestamp":{"type": "string"}
                                },
                              "required": [
                                    "text",
                                    "timestamp"
                                  ]
                              }
                        }
                  },
                  "required": [
                        "strength",
                        "explanation",
                        "evidence"
                      ]
              }
            },
          "improvement_areas": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "goal_id": {"type": "string"},
                        "area": {"type": "string"},
                        "identified_weakness": {"type": "string"},
                        "why_it_matters": {"type": "string"},
                        "recommendation": {"type": "string"},
                        "suggested_question": {"type": "string"},
                        "expected_outcome": {"type": "string"},
                        "priority": {
                            "type": "string",
                            "enum": [
                                "high",
                                "medium",
                                "low"
                              ]
                          },
                        "evidence": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "text": {"type": "string"},
                                    "timestamp": {"type": "string"}
                                  },
                                "required": [
                                    "text",
                                    "timestamp"
                                  ]
                              }
                        }
                    },
                    "required": [
                          "goal_id",
                          "area",
                          "identified_weakness",
                          "why_it_matters",
                          "recommendation",
                          "suggested_question",
                          "expected_outcome",
                          "priority",
                          "evidence"
                        ]
                  }
            },
          "next_visit_action_plan": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string"},
                        "related_goal_id": { "type": "string" },
                        "priority": {
                            "type": "string",
                            "enum": [
                                "high",
                                "medium",
                                "low"
                              ]
                          },
                        "success_criteria": {"type": "string"}
                      },
                    "required": [
                          "action",
                          "related_goal_id",
                          "priority",
                          "success_criteria"
                        ]
                  }
                }
        },
      "required": [
            "coaching_summary",
            "strengths",
            "improvement_areas",
            "next_visit_action_plan"
          ]
    }

  

superviser_agent_schema = {
          "type": "object",
          "properties": {
              "analysis_period": {"type": "string"},
              "data_sufficiency": {
                  "type": "string",
                  "enum": [
                      "sufficient",
                      "limited",
                      "insufficient"
                    ]
              },
            "performance_overview": {
                "type": "object",
                "properties": {
                      "overall_summary": {
                          "type": "string"
                        },
                      "performance_trend": {
                          "type": "string",
                          "enum": [
                            "improving",
                            "declining",
                            "stable",
                            "insufficient_data"
                          ]
                      },
                      "trend_explanation": {
                          "type": "string"
                        },
                      "strongest_area": {
                          "type": "string"
                        },
                      "weakest_area": {
                            "type": "string"
                         }
                  },
              "required": [
                    "overall_summary",
                    "performance_trend",
                    "trend_explanation",
                    "strongest_area",
                    "weakest_area"
                  ]
              },
            "follow_up_tracking": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "action_id": {
                            "type": "string"
                          },
                        "action": {
                            "type": "string"
                        },
                        "assigned_date": {
                            "type": "string"
                        },
                        "responsible_person": {
                            "type": "string"
                        },
                        "status": {
                            "type": "string",
                            "enum": [
                                "completed",
                                "partially_completed",
                                "pending",
                                "overdue",
                                "unable_to_verify"
                              ]
                         },
                        "completion_evidence": {
                              "type": "string"
                           },
                        "evidence_timestamp": {
                            "type": "string"
                          }
                     },
                    "required": [
                        "action_id",
                        "action",
                        "assigned_date",
                        "responsible_person",
                        "status",
                        "completion_evidence",
                        "evidence_timestamp"
                      ]
                  }
             },
            "recurring_performance_gaps": {
                  "type": "array",
                  "items": {
                    "type": "object",
                    "properties": {
                      "goal_id": {
                          "type": "string"
                      },
                      "goal_name": {
                          "type": "string"
                       },
                      "gap_description": {
                           "type": "string"
                       },
                      "occurrence_count": {
                         "type": "integer"
                       },
                      "affected_visits": {
                          "type": "array",
                          "items": {
                              "type": "string"
                            }
                      },
                      "business_impact": {
                            "type": "string"
                        },
                      "priority": {
                          "type": "string",
                          "enum": [
                             "high",
                             "medium",
                             "low"
                           ]
                         }
                     },
                    "required": [
                        "goal_id",
                        "goal_name",
                        "gap_description",
                        "occurrence_count",
                        "affected_visits",
                        "business_impact",
                        "priority"
                     ]
                 }
            },
            "performance_trends": {
                 "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                       "metric_name": {
                          "type": "string"
                        },
                       "trend": {
                          "type": "string",
                          "enum": [
                             "improving",
                             "declining",
                             "stable",
                             "insufficient_data"
                           ]
           },
          "observation": {
            "type": "string"
          },
          "supporting_visits": {
            "type": "array",
            "items": {
              "type": "string"
            }
          }
        },
        "required": [
          "metric_name",
          "trend",
          "observation",
          "supporting_visits"
        ]
      }
    },
            "supervisor_alerts": {
                  "type": "array",
                  "items": {
                      "type": "object",
                      "properties": {
                      "alert_type": {
                               "type": "string",
                                "enum": [
                                    "repeated_performance_gap",
                                    "overdue_follow_up",
                                    "declining_performance",
                                    "unresolved_retailer_requirement",
                                    "coaching_not_adopted",
                                    "other"
                                  ]
                              },
                      "description": {
                             "type": "string"
                        },
                      "priority": {
                            "type": "string",
                            "enum": [
                               "critical",
                               "high",
                               "medium",
                              "low"
                            ]
                        },
                      "recommended_supervisor_action": {
                            "type": "string"
                       },
                      "related_action_ids": {
                         "type": "array",
                         "items": {
                           "type": "string"
                         }
                        }
                      },
                  "required": [
                    "alert_type",
                    "description",
                    "priority",
                    "recommended_supervisor_action",
                    "related_action_ids"
                  ]
                }
              },
            "supervisor_recommendations": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "recommendation": {
                              "type": "string"
                        },
                        "reason": {
                            "type": "string"
                         },
                        "expected_outcome": {
                            "type": "string"
                        },
                        "priority": {
                            "type": "string",
                            "enum": [
                               "high",
                               "medium",
                               "low"
                            ]
                          }
                      },
                    "required": [
                      "recommendation",
                      "reason",
                      "expected_outcome",
                      "priority"
                    ]
                  }
              },
            "data_source": {
                "type": "string",
                "enum": [
                  "actual",
                  "simulated",
                  "mixed"
                ]
              }
          },
          "required": [
                "analysis_period",
                "data_sufficiency",
                "performance_overview",
                "follow_up_tracking",
                "recurring_performance_gaps",
                "performance_trends",
                "supervisor_alerts",
                "supervisor_recommendations",
                "data_source"
            ]
    }

conversation_details_schema = {
    "type": "object",
    "properties": {
        "questions_and_response": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "asked_by": {"type": "string"},
                    "response": {"type": "string"},
                    "response_by": {"type": "string"},
                    "timestamp": {"type": "string"},
                    "response_timestamp": {"type": "string"}
                },
                "required": [
                    "question", "asked_by", "response",
                    "response_by", "timestamp", "response_timestamp"
                ]
            }
        },

        "product_and_brand_ref": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"},
                    "product_brand": {"type": "string"},
                    "varient": {"type": "string"},
                    "mention_by": {"type": "string"},
                    "context": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "product_name", "product_brand", "varient",
                    "mention_by", "context", "timestamp"
                ]
            }
        },

        "competitor_mentions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "competitor_name": {"type": "string"},
                    "product_name": {"type": "string"},
                    "mention_by": {"type": "string"},
                    "context": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "competitor_name", "product_name",
                    "mention_by", "context", "timestamp"
                ]
            }
        },

        "stock_information": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"},
                    "quantity": {"type": "string"},
                    "unit": {"type": "string"},
                    "stock_status": {"type": "string"},
                    "mention_by": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "product_name", "quantity", "unit",
                    "stock_status", "mention_by", "timestamp"
                ]
            }
        },

        "price_and_scheme_dis": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string"},
                    "type": {"type": "string"},
                    "brand_name": {"type": "string"},
                    "varient": {"type": "string"},
                    "price": {"type": "string"},
                    "scheme": {"type": "string"},
                    "offer": {"type": "string"},
                    "discount": {"type": "string"},
                    "mention_by": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "product_name", "type", "brand_name", "varient",
                    "price", "scheme", "offer", "discount",
                    "mention_by", "timestamp"
                ]
            }
        },

        "retailer_objections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "objection_detail": {"type": "string"},
                    "category": {"type": "string"},
                    "response_from_sales_resp": {"type": "string"},
                    "resolution_status": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "objection_detail", "category",
                    "response_from_sales_resp",
                    "resolution_status", "timestamp"
                ]
            }
        },

        "commitments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "commitment": {"type": "string"},
                    "commitment_by": {"type": "string"},
                    "response": {"type": "string"},
                    "product_name": {"type": "string"},
                    "unit": {"type": "string"},
                    "varient": {"type": "string"},
                    "quantity": {"type": "string"},
                    "status": {"type": "string"},
                    "price": {"type": "string"},
                    "discount": {"type": "string"},
                    "delivery_time": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "commitment", "commitment_by", "response",
                    "product_name", "unit", "varient", "quantity",
                    "status", "price", "discount", "delivery_time",
                    "timestamp"
                ]
            }
        },

        "follow_up": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "requirement": {"type": "string"},
                    "related_product": {"type": "string"},
                    "action_required": {"type": "string"},
                    "responsible_person": {"type": "string"},
                    "deadline": {"type": "string"},
                    "status": {"type": "string"},
                    "timestamp": {"type": "string"}
                },
                "required": [
                    "requirement", "related_product",
                    "action_required", "responsible_person",
                    "deadline", "status", "timestamp"
                ]
            }
        }
    },

    "required": [
        "questions_and_response",
        "product_and_brand_ref",
        "competitor_mentions",
        "stock_information",
        "price_and_scheme_dis",
        "retailer_objections",
        "commitments",
        "follow_up"
    ]
}

business_goal_schema = {
    "type": "object",
    "properties": {
        "activities": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "activity": {
                        "type": "string"
                    },
                    "isDiscussed": {
                        "type": "boolean"
                    },
                    "status": {
                        "type": "string",
                        "enum": [
                            "covered_and_answered",
                            "discussed_but_incomplete",
                            "missed_not_covered",
                            "not_applicable_or_insufficient_evidence"
                        ]
                    },
                    "score": {
                        "type": "number"
                    },
                    "evaluation": {
                        "type": "string"
                    },
                    "evidence": {
                        "type": "array",
                        "items": {  
                            "type": "object",
                            "properties": {
                                
                                "speaker_name": {"type": "string"},
                                "description": {"type": "string"},
                                "timestamp": {"type": "string"},
                            },
                          
                            "required": ["speaker_name", "description", "timestamp"]
                        }
                    },
                },
                "required": [
                    "activity",
                    "isDiscussed",
                    "status",
                    "score",
                    "evaluation",
                    "evidence"
                ]
            }
        }
    },
    "required": ["activities"]
}

audio_file_anaylser_schema = {
    "type": "object",
    "properties": {
        "summary": {
            "type": "string"
        },
        "segments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "speaker": {"type": "string","string":"name"},
                    "timestamp": {"type": "string"},
                    "content": {"type": "string"},
                    "language": {"type": "string"},
                    "translation": {"type": "string"},
                    "emotion": {
                        "type": "string",
                        "enum": ["Happy", "Sad", "Angry", "Neutral"]
                    }
                },
                "required": [
                    "speaker",
                    "timestamp",
                    "content",
                    "language",
                    "translation",
                    "emotion"
                ]
            }
        }
    },
    "required": ["summary", "segments"]
}