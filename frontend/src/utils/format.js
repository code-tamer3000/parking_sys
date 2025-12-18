import { format, formatDistanceToNow } from 'date-fns';
import { ru } from 'date-fns/locale';

// Parse date string as UTC and format in UTC+5
const parseAsUTC = (dateString) => {
  if (!dateString) return new Date();
  
  // If date string doesn't have timezone info, treat it as UTC
  let utcDateString = dateString;
  if (!dateString.includes('Z') && !dateString.includes('+') && !dateString.match(/-\d{2}:\d{2}$/)) {
    utcDateString = dateString + 'Z';
  }
  
  return new Date(utcDateString);
};

// Format date showing UTC+5 timezone
export const formatDate = (dateString) => {
  if (!dateString) return 'Н/Д';
  try {
    const utcDate = parseAsUTC(dateString);
    // Use Intl.DateTimeFormat to get components in UTC+5
    const formatter = new Intl.DateTimeFormat('ru-RU', {
      timeZone: 'Asia/Yekaterinburg', // UTC+5
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    });
    
    const parts = formatter.formatToParts(utcDate);
    const day = parts.find(p => p.type === 'day')?.value || '';
    const month = parts.find(p => p.type === 'month')?.value || '';
    const year = parts.find(p => p.type === 'year')?.value || '';
    const hour = parts.find(p => p.type === 'hour')?.value || '';
    const minute = parts.find(p => p.type === 'minute')?.value || '';
    
    return `${day}.${month}.${year} ${hour}:${minute}`;
  } catch {
    return dateString;
  }
};

export const formatDateShort = (dateString) => {
  if (!dateString) return 'Н/Д';
  try {
    const utcDate = parseAsUTC(dateString);
    // Use Intl.DateTimeFormat to get components in UTC+5
    const formatter = new Intl.DateTimeFormat('ru-RU', {
      timeZone: 'Asia/Yekaterinburg', // UTC+5
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    });
    
    const parts = formatter.formatToParts(utcDate);
    const day = parts.find(p => p.type === 'day')?.value || '';
    const month = parts.find(p => p.type === 'month')?.value || '';
    const year = parts.find(p => p.type === 'year')?.value || '';
    
    return `${day}.${month}.${year}`;
  } catch {
    return dateString;
  }
};

export const formatTimeAgo = (dateString) => {
  if (!dateString) return 'Н/Д';
  try {
    // For "time ago", use UTC time directly (no conversion needed)
    const utcDate = parseAsUTC(dateString);
    return formatDistanceToNow(utcDate, { addSuffix: true, locale: ru });
  } catch {
    return dateString;
  }
};

export const formatCurrency = (amount) => {
  return new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: 'RUB',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
};

export const formatDuration = (minutes) => {
  if (minutes === null || minutes === undefined) return 'Н/Д';
  
  // Handle very small durations (less than 1 minute)
  if (minutes < 1) {
    const seconds = Math.round(minutes * 60);
    return `${seconds}с`;
  }
  
  const hours = Math.floor(minutes / 60);
  const mins = Math.floor(minutes % 60);
  const secs = Math.round((minutes % 1) * 60);
  
  if (hours > 0) {
    return `${hours}ч ${mins}м`;
  }
  if (mins > 0) {
    return secs > 0 ? `${mins}м ${secs}с` : `${mins}м`;
  }
  return `${secs}с`;
};

// Calculate duration from entry time to now (for active events)
export const calculateCurrentDuration = (entryTime) => {
  if (!entryTime) return null;
  try {
    // Parse entry time as UTC
    let utcDateString = entryTime;
    if (!entryTime.includes('Z') && !entryTime.includes('+') && !entryTime.match(/-\d{2}:\d{2}$/)) {
      utcDateString = entryTime + 'Z';
    }
    const entry = new Date(utcDateString);
    const now = new Date();
    const diffMs = now - entry;
    const diffMinutes = diffMs / (1000 * 60);
    return diffMinutes;
  } catch {
    return null;
  }
};

