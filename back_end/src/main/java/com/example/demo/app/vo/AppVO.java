package com.example.demo.app.vo;

import lombok.*;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AppVO {
    private Long id;
    private Long userId;
    private String name;
    private String description;
    private String avatar;
    
    // 模型配置
    private String systemPrompt;
    private String model;
    private BigDecimal temperature;
    private Integer maxTokens;
    private BigDecimal topP;
    private Integer topK;
    
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
