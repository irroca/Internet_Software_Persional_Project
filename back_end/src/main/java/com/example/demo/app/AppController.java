// src/main/java/com/example/demo/app/AppController.java
package com.example.demo.app;

import com.example.demo.app.dto.AppCreateRequest;
import com.example.demo.app.dto.AppUpdateRequest;
import com.example.demo.common.ApiResponse;
import com.example.demo.common.BusinessException;
import com.example.demo.app.vo.AppVO;
import com.example.demo.app.entity.AppEntity;
import com.example.demo.app.mapper.AppMapper;
import com.example.demo.auth.entity.UserEntity;
import jakarta.validation.Valid;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.*;

@RestController
@RequestMapping("/api/apps")
public class AppController {
    private final AppMapper appMapper;

    public AppController(AppMapper appMapper) {
        this.appMapper = appMapper;
    }

    /**
     * 获取当前用户的智能体列表
     */
    @GetMapping
    public ApiResponse<List<AppVO>> list() {
        Long userId = getCurrentUserId();
        List<AppEntity> entities = appMapper.findByUserId(userId);
        List<AppVO> out = entities.stream().map(this::toVO).toList();
        return ApiResponse.ok(out);
    }

    /**
     * 获取单个智能体详情
     */
    @GetMapping("/{id}")
    public ApiResponse<AppVO> getById(@PathVariable Long id) {
        Long userId = getCurrentUserId();
        AppEntity entity = appMapper.findById(id);
        
        if (entity == null || !entity.getUserId().equals(userId)) {
            throw new BusinessException(40400, "智能体不存在");
        }
        
        return ApiResponse.ok(toVO(entity));
    }

    /**
     * 创建智能体
     */
    @PostMapping
    public ApiResponse<AppVO> create(@Valid @RequestBody AppCreateRequest request) {
        Long userId = getCurrentUserId();
        
        AppEntity entity = AppEntity.builder()
                .userId(userId)
                .name(request.getName())
                .description(request.getDescription())
                .avatar(request.getAvatar() != null ? request.getAvatar() : 
                        "https://api.dicebear.com/7.x/bottts/svg?seed=" + UUID.randomUUID())
                .systemPrompt(request.getSystemPrompt())
                .model(request.getModel() != null ? request.getModel() : "qwen-plus")
                .temperature(request.getTemperature())
                .maxTokens(request.getMaxTokens())
                .topP(request.getTopP())
                .topK(request.getTopK())
                .createdAt(LocalDateTime.now())
                .updatedAt(LocalDateTime.now())
                .build();
        
        appMapper.insert(entity);
        return ApiResponse.ok(toVO(entity));
    }

    /**
     * 更新智能体
     */
    @PutMapping("/{id}")
    public ApiResponse<AppVO> update(@PathVariable Long id, @Valid @RequestBody AppUpdateRequest request) {
        Long userId = getCurrentUserId();
        
        // 检查智能体是否存在且属于当前用户
        if (appMapper.countByIdAndUserId(id, userId) == 0) {
            throw new BusinessException(40400, "智能体不存在");
        }
        
        AppEntity entity = AppEntity.builder()
                .id(id)
                .name(request.getName())
                .description(request.getDescription())
                .avatar(request.getAvatar())
                .systemPrompt(request.getSystemPrompt())
                .model(request.getModel())
                .temperature(request.getTemperature())
                .maxTokens(request.getMaxTokens())
                .topP(request.getTopP())
                .topK(request.getTopK())
                .updatedAt(LocalDateTime.now())
                .build();
        
        appMapper.update(entity);
        
        // 返回更新后的数据
        AppEntity updated = appMapper.findById(id);
        return ApiResponse.ok(toVO(updated));
    }

    /**
     * 删除智能体
     */
    @DeleteMapping("/{id}")
    public ApiResponse<Void> delete(@PathVariable Long id) {
        Long userId = getCurrentUserId();
        
        // 检查智能体是否存在且属于当前用户
        if (appMapper.countByIdAndUserId(id, userId) == 0) {
            throw new BusinessException(40400, "智能体不存在");
        }
        
        appMapper.deleteById(id);
        return ApiResponse.ok();
    }

    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !authentication.isAuthenticated()) {
            throw new BusinessException(40100, "未登录");
        }
        UserEntity user = (UserEntity) authentication.getPrincipal();
        return user.getId();
    }

    /**
     * Entity 转 VO
     */
    private AppVO toVO(AppEntity entity) {
        return AppVO.builder()
                .id(entity.getId())
                .userId(entity.getUserId())
                .name(entity.getName())
                .description(entity.getDescription())
                .avatar(entity.getAvatar())
                .systemPrompt(entity.getSystemPrompt())
                .model(entity.getModel())
                .temperature(entity.getTemperature())
                .maxTokens(entity.getMaxTokens())
                .topP(entity.getTopP())
                .topK(entity.getTopK())
                .createdAt(entity.getCreatedAt())
                .updatedAt(entity.getUpdatedAt())
                .build();
    }
}
