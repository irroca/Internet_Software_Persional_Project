// src/main/java/com/example/demo/app/mapper/AppMapper.java
package com.example.demo.app.mapper;

import com.example.demo.app.entity.AppEntity;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface AppMapper {
    // 根据用户ID查询该用户的所有智能体
    List<AppEntity> findByUserId(@Param("userId") Long userId);

    // 根据 ID 查询单个智能体
    AppEntity findById(@Param("id") Long id);

    // 新增智能体
    int insert(AppEntity app);

    // 更新智能体
    int update(AppEntity app);

    // 删除智能体
    int deleteById(@Param("id") Long id);

    // 检查智能体是否属于某用户
    int countByIdAndUserId(@Param("id") Long id, @Param("userId") Long userId);
}
