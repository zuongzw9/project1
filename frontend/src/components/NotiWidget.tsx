import React from 'react';

export const NotiWidget: React.FC = () => {
  return (
    <div className="p-4 bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700">
      <h4 className="font-semibold text-sm mb-2">Real-time Notifications</h4>
      <p className="text-xs text-gray-500">No new alerts.</p>
    </div>
  );
};

