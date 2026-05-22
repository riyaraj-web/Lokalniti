"use client";

import { useState } from "react";

interface Post {
  id: string;
  user_id: string;
  content: string;
  category?: string;
  upvotes: number;
  ai_verified: boolean;
  created_at: string;
  distance_km?: number;
}

interface CommunityPostProps {
  post: Post;
  onUpvote?: (postId: string) => void;
}

export default function CommunityPost({ post, onUpvote }: CommunityPostProps) {
  const [upvoted, setUpvoted] = useState(false);
  const [upvoteCount, setUpvoteCount] = useState(post.upvotes);

  const handleUpvote = () => {
    if (!upvoted && onUpvote) {
      onUpvote(post.id);
      setUpvoted(true);
      setUpvoteCount(upvoteCount + 1);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffMins < 1) return "Just now";
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow">
      <div className="flex justify-between items-start mb-3">
        <div className="flex items-center gap-2">
          {post.ai_verified && (
            <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded-full">
              ✓ AI Verified
            </span>
          )}
          {post.category && (
            <span className="text-xs bg-purple-100 text-purple-800 px-2 py-1 rounded-full">
              {post.category}
            </span>
          )}
        </div>
        <span className="text-xs text-gray-500">{formatDate(post.created_at)}</span>
      </div>

      <p className="text-gray-800 mb-3 whitespace-pre-wrap">{post.content}</p>

      <div className="flex items-center justify-between">
        <button
          onClick={handleUpvote}
          disabled={upvoted}
          className={`flex items-center gap-1 px-3 py-1 rounded-full text-sm ${
            upvoted
              ? "bg-purple-100 text-purple-800 cursor-not-allowed"
              : "bg-gray-100 text-gray-700 hover:bg-purple-100 hover:text-purple-800"
          }`}
        >
          <span>{upvoted ? "👍" : "👍🏼"}</span>
          <span>{upvoteCount}</span>
        </button>

        {post.distance_km !== undefined && (
          <span className="text-xs text-gray-500">
            📍 {post.distance_km} km away
          </span>
        )}
      </div>
    </div>
  );
}
