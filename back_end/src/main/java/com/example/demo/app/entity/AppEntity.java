// src/main/java/com/example/demo/app/entity/AppEntity.java
package com.example.demo.app.entity;

import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;
import lombok.Builder;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AppEntity {
    private Long id;
    private Long userId;        // 所属用户ID
    private String name;        // 智能体名称
    private String description; // 智能体描述
    private String avatar;      // 智能体图标
    
    // 模型配置
    private String systemPrompt; // 系统提示词(人设)
    private String model;        // 基座模型名称
    private BigDecimal temperature; // 采样温度
    private Integer maxTokens;   // 最大输出Token数
    private BigDecimal topP;     // 核采样概率阈值
    private Integer topK;        // 采样候选Token数量
    
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
