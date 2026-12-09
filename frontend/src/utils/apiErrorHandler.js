// utils/apiErrorHandler.js — централизованный разбор ошибок (слайд 13).
export function describeApiError(error) {
  if (error.response) {
    const { status, body } = error;
    switch (status) {
      case 400: return body?.detail ?? 'Неверные данные';
      case 401: return 'Необходима авторизация';
      case 403: return 'Доступ запрещен';
      case 404: return body?.detail ?? 'Ресурс не найден';
      case 409: return body?.detail ?? 'Конфликт данных'; // {detail, error_code: CONFLICT}
      case 422: return 'Ошибка валидации данных';
      case 500: return 'Внутренняя ошибка сервера';
      default: return body?.detail ?? 'Произошла ошибка';
    }
  }
  return 'Нет соединения с сервером'; // сеть недоступна
}
