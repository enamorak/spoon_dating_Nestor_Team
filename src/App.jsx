import React, { useState, useEffect } from 'react';

const API_BASE_URL = 'http://localhost:8000/api/v1';

// Константы для навигации
const VIEWS = {
  HOME: 'home',
  PROFILE: 'profile',
  SWIPE: 'swipe',
  MATCHES: 'matches',
  CHAT: 'chat'
};

// Компонент карточки для свайпа
const SwipeCard = ({ user, onLike, onPass, onReport, index }) => {
  const [isAnimating, setIsAnimating] = useState(false);
  const [animationType, setAnimationType] = useState('');
  const [showReportModal, setShowReportModal] = useState(false);
  const [reportReason, setReportReason] = useState('');

  const handleLike = () => {
    setIsAnimating(true);
    setAnimationType('like');
    setTimeout(() => {
      onLike(user.id);
    }, 300);
  };

  const handlePass = () => {
    setIsAnimating(true);
    setAnimationType('pass');
    setTimeout(() => {
      onPass(user.id);
    }, 300);
  };

  const handleReport = async () => {
    if (!reportReason.trim()) {
      alert('Пожалуйста, укажите причину жалобы');
      return;
    }

    try {
      if (onReport) {
        await onReport(user.id, reportReason);
        setShowReportModal(false);
        setReportReason('');
        alert('Жалоба успешно отправлена');
      }
    } catch (err) {
      console.error('Ошибка отправки жалобы:', err);
      alert('Ошибка отправки жалобы');
    }
  };

  return (
    <>
      <div
        className={`absolute inset-0 glass-card rounded-3xl overflow-hidden transition-all duration-500 ${
          isAnimating
            ? animationType === 'like'
              ? 'transform translate-x-full rotate-12 opacity-0 scale-110'
              : 'transform -translate-x-full -rotate-12 opacity-0 scale-110'
            : 'hover-lift'
        }`}
        style={{ zIndex: 100 - index }}
      >
        <div className="relative w-full h-full">
          {/* Кнопка "Пожаловаться" */}
          <button
            onClick={() => setShowReportModal(true)}
            className="absolute top-6 right-6 z-10 w-12 h-12 glass rounded-full flex items-center justify-center shadow-lg transition-all hover:bg-red-500/20 backdrop-blur-sm"
            title="Пожаловаться"
          >
            <span className="text-lg">⚠️</span>
          </button>

          {user.photo_url ? (
            <img
              src={user.photo_url}
              alt={user.name}
              className="w-full h-3/4 object-cover"
              onError={(e) => {
                e.target.src = `https://ui-avatars.com/api/?name=${user.name}&size=400&background=6366f1&color=fff&bold=true`;
              }}
            />
          ) : (
            <div className="w-full h-3/4 gradient-primary flex items-center justify-center">
              <span className="text-6xl text-white font-bold glow-text">
                {user.name.charAt(0).toUpperCase()}
              </span>
            </div>
          )}
          
          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 via-black/40 to-transparent p-8">
            <h2 className="text-4xl font-bold text-white mb-3 glow-text">{user.name}</h2>
            {user.bio && (
              <p className="text-white/90 text-lg font-light">{user.bio}</p>
            )}
          </div>
        </div>
      </div>

      {/* Модальное окно для жалобы */}
      {showReportModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className="glass rounded-3xl p-8 max-w-md w-full mx-4 border border-white/20 backdrop-blur-sm">
            <h3 className="text-2xl font-bold mb-4 text-white text-center">Пожаловаться</h3>
            <textarea
              value={reportReason}
              onChange={(e) => setReportReason(e.target.value)}
              className="w-full px-4 py-3 glass rounded-xl mb-6 text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
              rows="4"
              placeholder="Укажите причину жалобы..."
            />
            <div className="flex gap-4">
              <button
                onClick={() => {
                  setShowReportModal(false);
                  setReportReason('');
                }}
                className="flex-1 glass hover:bg-white/20 text-white font-semibold py-4 rounded-xl transition-all backdrop-blur-sm"
              >
                Отмена
              </button>
              <button
                onClick={handleReport}
                className="flex-1 gradient-secondary text-white font-semibold py-4 rounded-xl hover:shadow-lg transition-all"
              >
                Отправить
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

// Экран свайпов
const SwipeScreen = ({ userId, onBack, onMatch }) => {
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    loadSuggestions();
  }, [userId]);

  const loadSuggestions = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const endpoint = userId 
        ? `${API_BASE_URL}/suggestions/${userId}`
        : `${API_BASE_URL}/suggestions/1`;
      
      const response = await fetch(endpoint);
      
      if (!response.ok) {
        if (response.status === 400) {
          throw new Error('Профиль не заполнен. Пожалуйста, заполните профиль сначала.');
        }
        throw new Error('Ошибка загрузки предложений');
      }
      
      const data = await response.json();
      setSuggestions(data);
      setCurrentIndex(0);
    } catch (err) {
      setError(err.message);
      console.error('Ошибка загрузки предложений:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLike = async (swipedUserId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/swipe/${userId || 1}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          swiped_user_id: swipedUserId,
          is_like: true
        }),
      });

      if (!response.ok) {
        throw new Error('Ошибка отправки лайка');
      }

      const data = await response.json();
      
      if (data.is_match) {
        setTimeout(() => {
          alert('🎉 Это взаимный лайк! У вас новый мэтч!');
          if (onMatch) {
            onMatch();
          }
        }, 500);
      }
      
      setCurrentIndex((prev) => prev + 1);
    } catch (err) {
      console.error('Ошибка отправки лайка:', err);
      alert('Ошибка отправки лайка');
    }
  };

  const handlePass = async (swipedUserId) => {
    try {
      await fetch(`${API_BASE_URL}/swipe/${userId || 1}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          swiped_user_id: swipedUserId,
          is_like: false
        }),
      });
      
      setCurrentIndex((prev) => prev + 1);
    } catch (err) {
      console.error('Ошибка отправки пропуска:', err);
    }
  };

  const handleReport = async (reportedUserId, reason) => {
    try {
      const response = await fetch(`${API_BASE_URL}/report/${userId || 1}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          reported_user_id: reportedUserId,
          reason: reason
        }),
      });

      if (!response.ok) {
        throw new Error('Ошибка отправки жалобы');
      }
    } catch (err) {
      console.error('Ошибка отправки жалобы:', err);
      throw err;
    }
  };

  const currentUser = suggestions[currentIndex];

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-pink-800 to-indigo-900 flex flex-col items-center justify-center p-4 relative overflow-hidden">
      {/* Анимированный фон */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-1/2 -left-1/2 w-full h-full bg-gradient-to-r from-purple-600/20 to-pink-600/20 rounded-full blur-3xl float-animation"></div>
        <div className="absolute -bottom-1/2 -right-1/2 w-full h-full bg-gradient-to-r from-indigo-600/20 to-purple-600/20 rounded-full blur-3xl float-animation" style={{animationDelay: '2s'}}></div>
      </div>

      <button
        onClick={onBack}
        className="absolute top-6 left-6 glass hover:bg-white/20 text-white px-6 py-3 rounded-full shadow-lg transition-all z-10 backdrop-blur-sm"
      >
        ← Назад
      </button>

      <div className="w-full max-w-md relative z-10">
        <h1 className="text-5xl font-bold text-center mb-8 text-gradient glow-text">
          PriMatch
        </h1>

        {loading && (
          <div className="flex items-center justify-center h-96">
            <div className="glass rounded-2xl p-8 text-center backdrop-blur-sm">
              <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-pink-500 mx-auto mb-4"></div>
              <p className="text-white/80 text-lg">Ищем интересных людей...</p>
            </div>
          </div>
        )}

        {error && (
          <div className="glass rounded-2xl p-6 mb-6 border border-red-400/30 backdrop-blur-sm">
            <p className="text-red-200 font-bold text-lg mb-2">Ошибка:</p>
            <p className="text-red-100">{error}</p>
            <button
              onClick={loadSuggestions}
              className="mt-4 gradient-secondary text-white px-6 py-3 rounded-xl hover:shadow-lg transition-all"
            >
              Попробовать снова
            </button>
          </div>
        )}

        {!loading && !error && (
          <div className="relative h-96 mb-8">
            {suggestions.length === 0 ? (
              <div className="absolute inset-0 glass-card rounded-3xl flex items-center justify-center hover-lift backdrop-blur-sm">
                <div className="text-center p-8">
                  <p className="text-2xl text-white mb-4">Нет новых предложений</p>
                  <button
                    onClick={loadSuggestions}
                    className="gradient-primary text-white px-8 py-4 rounded-full hover:shadow-xl transition-all glow-animation"
                  >
                    Обновить
                  </button>
                </div>
              </div>
            ) : currentIndex >= suggestions.length ? (
              <div className="absolute inset-0 glass-card rounded-3xl flex items-center justify-center hover-lift backdrop-blur-sm">
                <div className="text-center p-8">
                  <p className="text-2xl text-white mb-4">Вы просмотрели всех!</p>
                  <button
                    onClick={loadSuggestions}
                    className="gradient-primary text-white px-8 py-4 rounded-full hover:shadow-xl transition-all"
                  >
                    Обновить
                  </button>
                </div>
              </div>
            ) : (
              <>
                {suggestions.slice(currentIndex, currentIndex + 3).map((user, idx) => (
                  <SwipeCard
                    key={user.id}
                    user={user}
                    onLike={handleLike}
                    onPass={handlePass}
                    onReport={handleReport}
                    index={idx}
                  />
                ))}
              </>
            )}
          </div>
        )}

        {!loading && !error && currentIndex < suggestions.length && (
          <div className="flex justify-center gap-8">
            <button
              onClick={() => currentUser && handlePass(currentUser.id)}
              className="w-24 h-24 rounded-full glass hover:bg-red-500/20 shadow-2xl flex items-center justify-center transition-all border-2 border-red-400/30 hover:border-red-400/60 hover-lift backdrop-blur-sm"
            >
              <span className="text-5xl text-red-400">✕</span>
            </button>
            <button
              onClick={() => currentUser && handleLike(currentUser.id)}
              className="w-24 h-24 rounded-full glass hover:bg-green-500/20 shadow-2xl flex items-center justify-center transition-all border-2 border-green-400/30 hover:border-green-400/60 hover-lift backdrop-blur-sm"
            >
              <span className="text-5xl text-green-400">♥</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

// Экран профиля
const ProfileScreen = ({ userId, onBack, onProfileCreated, onUserIdUpdate }) => {
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    bio: '',
    photo_url: ''
  });
  const [preferences, setPreferences] = useState({
    min_age: '',
    max_age: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [loadingPrefs, setLoadingPrefs] = useState(false);

  useEffect(() => {
    loadPreferences();
  }, [userId]);

  const loadPreferences = async () => {
    try {
      setLoadingPrefs(true);
      const response = await fetch(`${API_BASE_URL}/preferences/${userId || 1}`);
      if (response.ok) {
        const data = await response.json();
        if (data.min_age !== null && data.max_age !== null) {
          setPreferences({
            min_age: data.min_age.toString(),
            max_age: data.max_age.toString()
          });
        }
      }
    } catch (err) {
      console.error('Ошибка загрузки предпочтений:', err);
    } finally {
      setLoadingPrefs(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      const response = await fetch(`${API_BASE_URL}/profile/${userId || 1}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: formData.name,
          age: parseInt(formData.age),
          bio: formData.bio || null,
          photo_url: formData.photo_url || null,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Ошибка создания профиля');
      }

      const data = await response.json();
      
      if (data.user_id && onUserIdUpdate) {
        onUserIdUpdate(data.user_id);
      }

      setSuccess(true);
      if (onProfileCreated) {
        onProfileCreated();
      }
    } catch (err) {
      setError(err.message);
      console.error('Ошибка создания профиля:', err);
    } finally {
      setLoading(false);
    }
  };

  const handlePreferencesSubmit = async (e) => {
    e.preventDefault();
    setLoadingPrefs(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/preferences/${userId || 1}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          min_age: parseInt(preferences.min_age),
          max_age: parseInt(preferences.max_age),
        }),
      });

      if (!response.ok) {
        throw new Error('Ошибка сохранения предпочтений');
      }

      alert('Предпочтения успешно сохранены!');
    } catch (err) {
      setError(err.message);
      console.error('Ошибка сохранения предпочтений:', err);
      alert('Ошибка сохранения предпочтений');
    } finally {
      setLoadingPrefs(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-pink-800 to-indigo-900 flex items-center justify-center p-4 relative overflow-hidden">
      {/* Анимированный фон */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-1/2 -left-1/2 w-full h-full bg-gradient-to-r from-purple-600/20 to-pink-600/20 rounded-full blur-3xl float-animation"></div>
        <div className="absolute -bottom-1/2 -right-1/2 w-full h-full bg-gradient-to-r from-indigo-600/20 to-purple-600/20 rounded-full blur-3xl float-animation" style={{animationDelay: '2s'}}></div>
      </div>

      <button
        onClick={onBack}
        className="absolute top-6 left-6 glass hover:bg-white/20 text-white px-6 py-3 rounded-full shadow-lg transition-all z-10 backdrop-blur-sm"
      >
        ← Назад
      </button>

      <div className="w-full max-w-2xl relative z-10">
        <div className="glass rounded-3xl p-8 mb-6 border border-white/20 backdrop-blur-sm">
          <h1 className="text-4xl font-bold text-center mb-2 text-gradient glow-text">
            Создание профиля
          </h1>
          <p className="text-center text-white/60 mb-8 text-lg">Расскажите о себе, чтобы найти идеальные совпадения</p>

          {success && (
            <div className="glass border border-green-400/30 rounded-xl p-4 mb-6 text-green-200 text-center backdrop-blur-sm">
              ✅ Профиль успешно создан!
            </div>
          )}

          {error && (
            <div className="glass border border-red-400/30 rounded-xl p-4 mb-6 text-red-200 backdrop-blur-sm">
              <p className="font-bold">Ошибка:</p>
              <p>{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-white font-semibold mb-3 text-lg">
                  Имя *
                </label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-4 py-4 glass rounded-xl text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
                  placeholder="Введите ваше имя"
                />
              </div>

              <div>
                <label className="block text-white font-semibold mb-3 text-lg">
                  Возраст *
                </label>
                <input
                  type="number"
                  required
                  min="18"
                  max="100"
                  value={formData.age}
                  onChange={(e) => setFormData({ ...formData, age: e.target.value })}
                  className="w-full px-4 py-4 glass rounded-xl text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
                  placeholder="Введите ваш возраст"
                />
              </div>
            </div>

            <div>
              <label className="block text-white font-semibold mb-3 text-lg">
                Биография
              </label>
              <textarea
                value={formData.bio}
                onChange={(e) => setFormData({ ...formData, bio: e.target.value })}
                className="w-full px-4 py-4 glass rounded-xl text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
                rows="4"
                placeholder="Расскажите о себе, своих увлечениях и интересах..."
              />
            </div>

            <div>
              <label className="block text-white font-semibold mb-3 text-lg">
                URL фотографии
              </label>
              <input
                type="url"
                value={formData.photo_url}
                onChange={(e) => setFormData({ ...formData, photo_url: e.target.value })}
                className="w-full px-4 py-4 glass rounded-xl text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
                placeholder="https://example.com/photo.jpg"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full gradient-primary text-white font-bold py-4 rounded-xl hover:shadow-xl transition-all text-lg disabled:opacity-50 disabled:cursor-not-allowed glow-animation"
            >
              {loading ? '✨ Сохранение...' : '🎯 Создать профиль'}
            </button>
          </form>
        </div>

        {/* Настройки подбора */}
        <div className="glass rounded-3xl p-8 border border-white/20 backdrop-blur-sm">
          <h2 className="text-3xl font-bold text-center mb-2 text-gradient">
            Настройки Подбора
          </h2>
          <p className="text-center text-white/60 mb-8 text-lg">Настройте параметры для идеальных совпадений</p>

          <form onSubmit={handlePreferencesSubmit} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-white font-semibold mb-3 text-lg">
                  Минимальный возраст
                </label>
                <input
                  type="number"
                  min="18"
                  max="100"
                  value={preferences.min_age}
                  onChange={(e) => setPreferences({ ...preferences, min_age: e.target.value })}
                  className="w-full px-4 py-4 glass rounded-xl text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
                  placeholder="18"
                />
              </div>

              <div>
                <label className="block text-white font-semibold mb-3 text-lg">
                  Максимальный возраст
                </label>
                <input
                  type="number"
                  min="18"
                  max="100"
                  value={preferences.max_age}
                  onChange={(e) => setPreferences({ ...preferences, max_age: e.target.value })}
                  className="w-full px-4 py-4 glass rounded-xl text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
                  placeholder="35"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loadingPrefs}
              className="w-full gradient-secondary text-white font-bold py-4 rounded-xl hover:shadow-xl transition-all text-lg disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loadingPrefs ? '💾 Сохранение...' : '⚡ Сохранить предпочтения'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

// Экран мэтчей
const MatchesScreen = ({ userId, onBack, onOpenChat }) => {
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadMatches();
  }, [userId]);

  const loadMatches = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await fetch(`${API_BASE_URL}/matches/${userId || 1}`);

      if (!response.ok) {
        throw new Error('Ошибка загрузки мэтчей');
      }

      const data = await response.json();
      setMatches(data);
    } catch (err) {
      setError(err.message);
      console.error('Ошибка загрузки мэтчей:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-pink-800 to-indigo-900 p-4 relative overflow-hidden">
      {/* Анимированный фон */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-1/2 -left-1/2 w-full h-full bg-gradient-to-r from-purple-600/20 to-pink-600/20 rounded-full blur-3xl float-animation"></div>
        <div className="absolute -bottom-1/2 -right-1/2 w-full h-full bg-gradient-to-r from-indigo-600/20 to-purple-600/20 rounded-full blur-3xl float-animation" style={{animationDelay: '2s'}}></div>
      </div>

      <button
        onClick={onBack}
        className="absolute top-6 left-6 glass hover:bg-white/20 text-white px-6 py-3 rounded-full shadow-lg transition-all z-10 backdrop-blur-sm"
      >
        ← Назад
      </button>

      <div className="max-w-6xl mx-auto pt-16 relative z-10">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-5xl font-bold text-gradient glow-text mb-2">
              Ваши Мэтчи
            </h1>
            <p className="text-white/60 text-lg">Люди, которые тоже вас лайкнули</p>
          </div>
          <button
            onClick={loadMatches}
            className="glass hover:bg-white/20 text-white px-6 py-3 rounded-full shadow-lg transition-all border border-white/20 backdrop-blur-sm"
            title="Обновить список мэтчей"
          >
            🔄 Обновить
          </button>
        </div>

        {loading && (
          <div className="flex items-center justify-center h-64">
            <div className="glass rounded-2xl p-8 text-center backdrop-blur-sm">
              <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-pink-500 mx-auto mb-4"></div>
              <p className="text-white/80 text-lg">Загружаем ваши мэтчи...</p>
            </div>
          </div>
        )}

        {error && (
          <div className="glass rounded-2xl p-6 mb-6 border border-red-400/30 backdrop-blur-sm">
            <p className="text-red-200 font-bold text-lg mb-2">Ошибка:</p>
            <p className="text-red-100">{error}</p>
            <button
              onClick={loadMatches}
              className="mt-4 gradient-secondary text-white px-6 py-3 rounded-xl hover:shadow-lg transition-all"
            >
              Попробовать снова
            </button>
          </div>
        )}

        {!loading && !error && matches.length === 0 && (
          <div className="glass rounded-3xl p-12 text-center backdrop-blur-sm hover-lift">
            <div className="text-6xl mb-4">💝</div>
            <p className="text-2xl text-white mb-4">У вас пока нет мэтчей</p>
            <p className="text-white/60 text-lg mb-6">Начните свайпать, чтобы найти совпадения!</p>
            <button
              onClick={onBack}
              className="gradient-primary text-white px-8 py-4 rounded-full hover:shadow-xl transition-all"
            >
              Начать поиск
            </button>
          </div>
        )}

        {!loading && !error && matches.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {matches.map((match) => (
              <div
                key={match.id}
                className="glass-card rounded-3xl overflow-hidden hover-lift cursor-pointer border border-white/20 backdrop-blur-sm"
                onClick={() => onOpenChat && onOpenChat(match)}
              >
                {match.photo_url ? (
                  <img
                    src={match.photo_url}
                    alt={match.name}
                    className="w-full h-64 object-cover"
                    onError={(e) => {
                      e.target.src = `https://ui-avatars.com/api/?name=${match.name}&size=400&background=6366f1&color=fff&bold=true`;
                    }}
                  />
                ) : (
                  <div className="w-full h-64 gradient-primary flex items-center justify-center">
                    <span className="text-6xl text-white font-bold glow-text">
                      {match.name.charAt(0).toUpperCase()}
                    </span>
                  </div>
                )}
                <div className="p-6">
                  <h3 className="text-2xl font-bold text-white mb-3">{match.name}</h3>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      if (onOpenChat) onOpenChat(match);
                    }}
                    className="w-full gradient-secondary text-white font-bold py-3 rounded-xl hover:shadow-lg transition-all"
                  >
                    💌 Написать сообщение
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Экран чата
const ChatScreen = ({ userId, match, onBack }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const mockMessages = [
      {
        id: 1,
        sender_id: match.id,
        receiver_id: userId,
        text: 'Привет! Как дела? 😊',
        created_at: new Date(Date.now() - 3600000).toISOString(),
        is_sent: false
      },
      {
        id: 2,
        sender_id: userId,
        receiver_id: match.id,
        text: 'Привет! Все отлично, спасибо! А у тебя как?',
        created_at: new Date(Date.now() - 1800000).toISOString(),
        is_sent: true
      },
      {
        id: 3,
        sender_id: match.id,
        receiver_id: userId,
        text: 'Тоже всё хорошо! Рад, что мы совпали! 🌟',
        created_at: new Date(Date.now() - 600000).toISOString(),
        is_sent: false
      }
    ];
    setMessages(mockMessages);
  }, [match, userId]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!newMessage.trim()) return;

    const message = {
      id: messages.length + 1,
      sender_id: userId,
      receiver_id: match.id,
      text: newMessage,
      created_at: new Date().toISOString(),
      is_sent: true
    };

    setMessages([...messages, message]);
    setNewMessage('');
    
    setTimeout(() => {
      const reply = {
        id: messages.length + 2,
        sender_id: match.id,
        receiver_id: userId,
        text: 'Класс! Очень интересно! 🎉',
        created_at: new Date().toISOString(),
        is_sent: false
      };
      setMessages((prev) => [...prev, reply]);
    }, 1000);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-pink-800 to-indigo-900 flex flex-col relative overflow-hidden">
      {/* Анимированный фон */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-1/2 -left-1/2 w-full h-full bg-gradient-to-r from-purple-600/20 to-pink-600/20 rounded-full blur-3xl float-animation"></div>
        <div className="absolute -bottom-1/2 -right-1/2 w-full h-full bg-gradient-to-r from-indigo-600/20 to-purple-600/20 rounded-full blur-3xl float-animation" style={{animationDelay: '2s'}}></div>
      </div>

      {/* Шапка чата */}
      <div className="glass border-b border-white/20 p-4 flex items-center gap-4 relative z-10 backdrop-blur-sm">
        <button
          onClick={onBack}
          className="text-white hover:bg-white/20 w-12 h-12 rounded-full flex items-center justify-center transition-all"
        >
          ←
        </button>
        {match.photo_url ? (
          <img
            src={match.photo_url}
            alt={match.name}
            className="w-14 h-14 rounded-full object-cover border-2 border-white/30"
            onError={(e) => {
              e.target.src = `https://ui-avatars.com/api/?name=${match.name}&size=100&background=6366f1&color=fff&bold=true`;
            }}
          />
        ) : (
          <div className="w-14 h-14 rounded-full gradient-primary flex items-center justify-center border-2 border-white/30">
            <span className="text-white font-bold text-xl">
              {match.name.charAt(0).toUpperCase()}
            </span>
          </div>
        )}
        <div className="flex-1">
          <h2 className="text-xl font-bold text-white">{match.name}</h2>
          <p className="text-white/60 text-sm">В сети</p>
        </div>
      </div>

      {/* Сообщения */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 relative z-10">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.is_sent ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs lg:max-w-md px-6 py-4 rounded-3xl backdrop-blur-sm ${
                message.is_sent
                  ? 'gradient-primary text-white'
                  : 'glass text-white border border-white/20'
              }`}
            >
              <p className="text-lg">{message.text}</p>
              <p className={`text-xs mt-2 ${message.is_sent ? 'text-white/70' : 'text-white/60'}`}>
                {new Date(message.created_at).toLocaleTimeString('ru-RU', {
                  hour: '2-digit',
                  minute: '2-digit'
                })}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Поле ввода */}
      <form onSubmit={handleSendMessage} className="glass border-t border-white/20 p-4 relative z-10 backdrop-blur-sm">
        <div className="flex gap-3">
          <input
            type="text"
            value={newMessage}
            onChange={(e) => setNewMessage(e.target.value)}
            className="flex-1 px-6 py-4 glass rounded-full text-white placeholder-white/60 focus:ring-2 focus:ring-pink-500 border border-white/20"
            placeholder="Написать сообщение..."
          />
          <button
            type="submit"
            disabled={loading || !newMessage.trim()}
            className="gradient-primary text-white font-bold px-8 py-4 rounded-full hover:shadow-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            📨
          </button>
        </div>
      </form>
    </div>
  );
};

// Главный компонент приложения
function App() {
  const [currentView, setCurrentView] = useState(VIEWS.HOME);
  const [userId, setUserId] = useState(1);
  const [selectedMatch, setSelectedMatch] = useState(null);

  const createMockUsers = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/mock-users`, {
        method: 'POST',
      });
      const data = await response.json();
      alert('🎭 Тестовые пользователи созданы! Теперь можно начинать поиск.');
    } catch (err) {
      console.error('Ошибка создания тестовых пользователей:', err);
      alert('Ошибка создания тестовых пользователей');
    }
  };

  const handleOpenChat = (match) => {
    setSelectedMatch(match);
    setCurrentView(VIEWS.CHAT);
  };

  return (
    <div className="min-h-screen">
      {currentView === VIEWS.HOME && (
        <div className="min-h-screen bg-gradient-to-br from-purple-900 via-pink-800 to-indigo-900 flex flex-col items-center justify-center p-4 relative overflow-hidden">
          {/* Анимированный фон */}
          <div className="absolute inset-0 overflow-hidden">
            <div className="absolute -top-1/2 -left-1/2 w-full h-full bg-gradient-to-r from-purple-600/20 to-pink-600/20 rounded-full blur-3xl float-animation"></div>
            <div className="absolute -bottom-1/2 -right-1/2 w-full h-full bg-gradient-to-r from-indigo-600/20 to-purple-600/20 rounded-full blur-3xl float-animation" style={{animationDelay: '2s'}}></div>
            <div className="absolute top-1/4 left-1/4 w-32 h-32 bg-pink-500/30 rounded-full blur-2xl float-animation" style={{animationDelay: '1s'}}></div>
            <div className="absolute bottom-1/4 right-1/4 w-24 h-24 bg-purple-500/30 rounded-full blur-2xl float-animation" style={{animationDelay: '3s'}}></div>
          </div>

          <div className="text-center mb-16 relative z-10">
            <h1 className="text-8xl font-bold text-gradient glow-text mb-6">
              PriMatch
            </h1>
            <p className="text-2xl text-white/80 mb-2">Дейтинг-сервис с Zero-Trust архитектурой</p>
            <p className="text-xl text-white/60">Найдите свою идеальную пару с полной конфиденциальностью</p>
          </div>

          <div className="w-full max-w-md space-y-5 relative z-10">
            <button
              onClick={() => setCurrentView(VIEWS.PROFILE)}
              className="w-full gradient-primary text-white font-bold py-6 rounded-2xl text-2xl hover:shadow-2xl transition-all glow-animation hover-lift"
            >
              ✨ Создать профиль
            </button>

            <button
              onClick={() => setCurrentView(VIEWS.SWIPE)}
              className="w-full glass hover:bg-white/20 text-white font-bold py-6 rounded-2xl text-2xl hover:shadow-2xl transition-all border border-white/20 backdrop-blur-sm hover-lift"
            >
              🔍 Найти совпадения
            </button>

            <button
              onClick={() => setCurrentView(VIEWS.MATCHES)}
              className="w-full glass hover:bg-white/20 text-white font-bold py-6 rounded-2xl text-2xl hover:shadow-2xl transition-all border border-white/20 backdrop-blur-sm hover-lift"
            >
              💝 Мои мэтчи
            </button>

            <div className="pt-8">
              <button
                onClick={createMockUsers}
                className="w-full glass hover:bg-white/20 text-white/80 font-semibold py-4 rounded-2xl text-base hover:shadow-xl transition-all border border-white/10 backdrop-blur-sm hover-lift"
              >
                🎭 Создать тестовых пользователей
              </button>
            </div>
          </div>

          <div className="absolute bottom-6 text-center text-white/40 text-sm">
            Ваши данные в полной безопасности 🔒
          </div>
        </div>
      )}

      {currentView === VIEWS.PROFILE && (
        <ProfileScreen
          userId={userId}
          onBack={() => setCurrentView(VIEWS.HOME)}
          onProfileCreated={() => {
            alert('🎉 Профиль создан! Теперь вы можете искать совпадения.');
            setCurrentView(VIEWS.HOME);
          }}
          onUserIdUpdate={(newUserId) => {
            setUserId(newUserId);
          }}
        />
      )}

      {currentView === VIEWS.SWIPE && (
        <SwipeScreen
          userId={userId}
          onBack={() => setCurrentView(VIEWS.HOME)}
          onMatch={() => {
            setCurrentView(VIEWS.MATCHES);
          }}
        />
      )}

      {currentView === VIEWS.MATCHES && (
        <MatchesScreen
          userId={userId}
          onBack={() => setCurrentView(VIEWS.HOME)}
          onOpenChat={handleOpenChat}
          key={userId}
        />
      )}

      {currentView === VIEWS.CHAT && selectedMatch && (
        <ChatScreen
          userId={userId}
          match={selectedMatch}
          onBack={() => setCurrentView(VIEWS.MATCHES)}
        />
      )}
    </div>
  );
}

export default App;