import sys

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = lines[:685] + [
    "# ----------------- RESUME HISTORY ENDPOINT -----------------\n",
    "\n",
    "@app.route('/api/resumes', methods=['GET'])\n",
    "def get_user_resumes():\n",
    "    user_id = request.args.get('user_id')\n",
    "    if not user_id:\n",
    "        return jsonify({\"error\": \"User ID is required\"}), 400\n",
    "        \n",
    "    try:\n",
    "        histories = AnalysisHistory.query.filter_by(user_id=user_id).order_by(AnalysisHistory.created_at.desc()).all()\n",
    "        results = []\n",
    "        for h in histories:\n",
    "            resume = Resume.query.get(h.resume_id)\n",
    "            if resume:\n",
    "                data = h.to_dict()\n",
    "                data['filename'] = resume.filename\n",
    "                data['parsed_skills'] = resume.parsed_skills\n",
    "                results.append(data)\n",
    "                \n",
    "        return jsonify(results), 200\n",
    "    except Exception as e:\n",
    "        logger.error(f\"Error fetching resumes: {e}\", exc_info=True)\n",
    "        return jsonify({\"error\": str(e)}), 500\n",
    "\n"
] + lines[782:]

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
