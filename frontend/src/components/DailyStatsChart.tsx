import React, { useEffect, useState } from 'react';
import { getDailyResults } from '../services/api';

const DailyStatsChart: React.FC = () => {
    const [stats, setStats] = useState<{ pass: number; fail: number }>({ pass: 0, fail: 0 });
    const [loaded, setLoaded] = useState(false);

    useEffect(() => {
        const loadStats = async () => {
            try {
                const results = await getDailyResults();
                const pass = results.filter((r) => r.status === 'PASS').length;
                const fail = results.filter((r) => r.status === 'FAIL').length;
                setStats({ pass, fail });
            } catch (error) {
                console.error('Failed to load daily stats', error);
            } finally {
                setLoaded(true);
            }
        };
        loadStats();
    }, []);

    const total = stats.pass + stats.fail;

    return (
        <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-200 dark:border-gray-700 mb-8">
            <h2 className="text-xl font-bold dark:text-white mb-4">Today's Overview 📊</h2>

            {!loaded ? (
                /* skeleton while fetching */
                <div className="h-4 w-full bg-gray-100 dark:bg-gray-700 rounded-full animate-pulse" />
            ) : total === 0 ? (
                /* empty state — no runs today */
                <div className="flex flex-col items-center justify-center py-4 gap-2 text-gray-400 dark:text-gray-500">
                    <span className="text-3xl">🏁</span>
                    <p className="text-sm">No tests have run today yet. Queue a job to see stats here.</p>
                </div>
            ) : (
                <>
                    <div className="flex items-center justify-between mb-2 text-sm text-gray-500">
                        <span>{total} Execution{total !== 1 ? 's' : ''}</span>
                        <div className="flex gap-3">
                            <span className="flex items-center gap-1">
                                <span className="w-2 h-2 rounded-full bg-green-500 inline-block" />
                                {stats.pass} Pass
                            </span>
                            <span className="flex items-center gap-1">
                                <span className="w-2 h-2 rounded-full bg-red-500 inline-block" />
                                {stats.fail} Fail
                            </span>
                        </div>
                    </div>
                    <div className="h-4 w-full bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden flex">
                        <div
                            style={{ width: `${(stats.pass / total) * 100}%` }}
                            className="h-full bg-green-500 transition-all duration-500"
                        />
                        <div
                            style={{ width: `${(stats.fail / total) * 100}%` }}
                            className="h-full bg-red-500 transition-all duration-500"
                        />
                    </div>
                    <div className="mt-2 text-xs text-right text-gray-400">
                        {Math.round((stats.pass / total) * 100)}% pass rate today
                    </div>
                </>
            )}
        </div>
    );
};

export default DailyStatsChart;
