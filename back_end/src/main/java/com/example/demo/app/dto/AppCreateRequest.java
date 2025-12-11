package com.example.demo.app.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import lombok.Data;

import java.math.BigDecimal;

@Data
public class AppCreateRequest {
    @NotBlank(message = "智能体名称不能为空")
    @Size(max = 100, message = "名称长度不能超过100个字符")
    private String name;

    @Size(max = 2000, message = "描述长度不能超过2000个字符")
    private String description;

    private String avatar;
    
    // 模型配置
    private String systemPrompt;
    
    private String model;
    
    @DecimalMin(value = "0", message = "temperature最小值为0")
    @DecimalMax(value = "2", message = "temperature最大值为2")
    private BigDecimal temperature;
    
    @Min(value = 1, message = "maxTokens最小值为1")
    @Max(value = 8000, message = "maxTokens最大值为8000")
    private Integer maxTokens;
    
    @DecimalMin(value = "0", message = "topP最小值为0")
    @DecimalMax(value = "1", message = "topP最大值为1")
    private BigDecimal topP;
    
    @Min(value = 1, message = "topK最小值为1")
    @Max(value = 100, message = "topK最大值为100")
    private Integer topK;
}
