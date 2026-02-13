from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def put_food_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFoodItemsId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    calories_per_100g: Union[int, float] = raw_data.calories_per_100g
    protein_g: float = raw_data.protein_g
    carbs_g: float = raw_data.carbs_g
    fat_g: float = raw_data.fat_g

    query = db.query(models.FoodItems)
    query = query.filter(and_(models.FoodItems.id == id))
    food_items_edited_record = query.first()

    if food_items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "fat_g": fat_g,
            "carbs_g": carbs_g,
            "protein_g": protein_g,
            "calories_per_100g": calories_per_100g,
        }.items():
            setattr(food_items_edited_record, key, value)

        db.commit()

        # db.refresh(food_items_edited_record)

        food_items_edited_record = (
            food_items_edited_record.to_dict()
            if hasattr(food_items_edited_record, "to_dict")
            else vars(food_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_edited_record": food_items_edited_record},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    daily_calorie_goal: Union[int, float] = raw_data.daily_calorie_goal
    current_weight_kg: float = raw_data.current_weight_kg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
        "current_weight_kg": current_weight_kg,
        "daily_calorie_goal": daily_calorie_goal,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_weight_history_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.WeightHistory)
    query = query.filter(and_(models.WeightHistory.id == id))

    weight_history_one = query.first()

    weight_history_one = (
        (
            weight_history_one.to_dict()
            if hasattr(weight_history_one, "to_dict")
            else vars(weight_history_one)
        )
        if weight_history_one
        else weight_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_history_one": weight_history_one},
    }
    return res


async def get_water_logs(request: Request, db: Session):

    query = db.query(models.WaterLogs)

    water_logs_all = query.all()
    water_logs_all = (
        [new_data.to_dict() for new_data in water_logs_all]
        if water_logs_all
        else water_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"water_logs_all": water_logs_all},
    }
    return res


async def get_water_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.WaterLogs)
    query = query.filter(and_(models.WaterLogs.id == id))

    water_logs_one = query.first()

    water_logs_one = (
        (
            water_logs_one.to_dict()
            if hasattr(water_logs_one, "to_dict")
            else vars(water_logs_one)
        )
        if water_logs_one
        else water_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"water_logs_one": water_logs_one},
    }
    return res


async def put_weight_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWeightHistoryId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    weight_kg: float = raw_data.weight_kg
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.WeightHistory)
    query = query.filter(and_(models.WeightHistory.id == id))
    weight_history_edited_record = query.first()

    if weight_history_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "weight_kg": weight_kg,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(weight_history_edited_record, key, value)

        db.commit()

        # db.refresh(weight_history_edited_record)

        weight_history_edited_record = (
            weight_history_edited_record.to_dict()
            if hasattr(weight_history_edited_record, "to_dict")
            else vars(weight_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_history_edited_record": weight_history_edited_record},
    }
    return res


async def get_food_items(request: Request, db: Session):

    query = db.query(models.FoodItems)

    food_items_all = query.all()
    food_items_all = (
        [new_data.to_dict() for new_data in food_items_all]
        if food_items_all
        else food_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_all": food_items_all},
    }
    return res


async def get_weight_history(request: Request, db: Session):

    query = db.query(models.WeightHistory)

    weight_history_all = query.all()
    weight_history_all = (
        [new_data.to_dict() for new_data in weight_history_all]
        if weight_history_all
        else weight_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_history_all": weight_history_all},
    }
    return res


async def get_meal_logs(request: Request, db: Session):

    query = db.query(models.MealLogs)

    meal_logs_all = query.all()
    meal_logs_all = (
        [new_data.to_dict() for new_data in meal_logs_all]
        if meal_logs_all
        else meal_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_all": meal_logs_all},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_food_items_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.FoodItems)
    query = query.filter(and_(models.FoodItems.id == id))

    food_items_one = query.first()

    food_items_one = (
        (
            food_items_one.to_dict()
            if hasattr(food_items_one, "to_dict")
            else vars(food_items_one)
        )
        if food_items_one
        else food_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_one": food_items_one},
    }
    return res


async def get_meal_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.MealLogs)
    query = query.filter(and_(models.MealLogs.id == id))

    meal_logs_one = query.first()

    meal_logs_one = (
        (
            meal_logs_one.to_dict()
            if hasattr(meal_logs_one, "to_dict")
            else vars(meal_logs_one)
        )
        if meal_logs_one
        else meal_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_one": meal_logs_one},
    }
    return res


async def post_water_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWaterLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    amount_ml: Union[int, float] = raw_data.amount_ml
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "amount_ml": amount_ml,
        "logged_at_dt": logged_at_dt,
    }
    new_water_logs = models.WaterLogs(**record_to_be_added)
    db.add(new_water_logs)
    db.commit()
    # db.refresh(new_water_logs)
    water_logs_inserted_record = new_water_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"water_logs_inserted_record": water_logs_inserted_record},
    }
    return res


async def post_food_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostFoodItems,
):
    name: str = raw_data.name
    calories_per_100g: Union[int, float] = raw_data.calories_per_100g
    protein_g: float = raw_data.protein_g
    carbs_g: float = raw_data.carbs_g
    fat_g: float = raw_data.fat_g

    record_to_be_added = {
        "name": name,
        "fat_g": fat_g,
        "carbs_g": carbs_g,
        "protein_g": protein_g,
        "calories_per_100g": calories_per_100g,
    }
    new_food_items = models.FoodItems(**record_to_be_added)
    db.add(new_food_items)
    db.commit()
    # db.refresh(new_food_items)
    food_items_inserted_record = new_food_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_inserted_record": food_items_inserted_record},
    }
    return res


async def post_weight_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostWeightHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    weight_kg: float = raw_data.weight_kg
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "weight_kg": weight_kg,
        "recorded_at_dt": recorded_at_dt,
    }
    new_weight_history = models.WeightHistory(**record_to_be_added)
    db.add(new_weight_history)
    db.commit()
    # db.refresh(new_weight_history)
    weight_history_inserted_record = new_weight_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_history_inserted_record": weight_history_inserted_record},
    }
    return res


async def post_meal_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostMealLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    food_id: Union[int, float] = raw_data.food_id
    meal_type: str = raw_data.meal_type
    serving_size_g: float = raw_data.serving_size_g
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "food_id": food_id,
        "user_id": user_id,
        "meal_type": meal_type,
        "logged_at_dt": logged_at_dt,
        "serving_size_g": serving_size_g,
    }
    new_meal_logs = models.MealLogs(**record_to_be_added)
    db.add(new_meal_logs)
    db.commit()
    # db.refresh(new_meal_logs)
    meal_logs_inserted_record = new_meal_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_inserted_record": meal_logs_inserted_record},
    }
    return res


async def put_water_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWaterLogsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount_ml: Union[int, float] = raw_data.amount_ml
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.WaterLogs)
    query = query.filter(and_(models.WaterLogs.id == id))
    water_logs_edited_record = query.first()

    if water_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "amount_ml": amount_ml,
            "logged_at_dt": logged_at_dt,
        }.items():
            setattr(water_logs_edited_record, key, value)

        db.commit()

        # db.refresh(water_logs_edited_record)

        water_logs_edited_record = (
            water_logs_edited_record.to_dict()
            if hasattr(water_logs_edited_record, "to_dict")
            else vars(water_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"water_logs_edited_record": water_logs_edited_record},
    }
    return res


async def put_meal_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMealLogsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    food_id: Union[int, float] = raw_data.food_id
    meal_type: str = raw_data.meal_type
    serving_size_g: float = raw_data.serving_size_g
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.MealLogs)
    query = query.filter(and_(models.MealLogs.id == id))
    meal_logs_edited_record = query.first()

    if meal_logs_edited_record:
        for key, value in {
            "id": id,
            "food_id": food_id,
            "user_id": user_id,
            "meal_type": meal_type,
            "logged_at_dt": logged_at_dt,
            "serving_size_g": serving_size_g,
        }.items():
            setattr(meal_logs_edited_record, key, value)

        db.commit()

        # db.refresh(meal_logs_edited_record)

        meal_logs_edited_record = (
            meal_logs_edited_record.to_dict()
            if hasattr(meal_logs_edited_record, "to_dict")
            else vars(meal_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_edited_record": meal_logs_edited_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    daily_calorie_goal: Union[int, float] = raw_data.daily_calorie_goal
    current_weight_kg: float = raw_data.current_weight_kg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
            "current_weight_kg": current_weight_kg,
            "daily_calorie_goal": daily_calorie_goal,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_water_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.WaterLogs)
    query = query.filter(and_(models.WaterLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        water_logs_deleted = record_to_delete.to_dict()
    else:
        water_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"water_logs_deleted": water_logs_deleted},
    }
    return res


async def delete_meal_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.MealLogs)
    query = query.filter(and_(models.MealLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        meal_logs_deleted = record_to_delete.to_dict()
    else:
        meal_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_deleted": meal_logs_deleted},
    }
    return res


async def delete_food_items_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.FoodItems)
    query = query.filter(and_(models.FoodItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        food_items_deleted = record_to_delete.to_dict()
    else:
        food_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_deleted": food_items_deleted},
    }
    return res


async def delete_weight_history_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.WeightHistory)
    query = query.filter(and_(models.WeightHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        weight_history_deleted = record_to_delete.to_dict()
    else:
        weight_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_history_deleted": weight_history_deleted},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
